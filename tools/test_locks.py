#!/usr/bin/env python3
"""Tests for tools/locks.py. Runs only inside a temp sandbox (never touches the real project).
Usage: python tools/test_locks.py"""
import datetime as dt
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
LOCKS = os.path.join(HERE, "locks.py")


def rj(fp):
    with open(fp, encoding="utf-8") as f:
        return json.load(f)


def wj(fp, d):
    with open(fp, "w", encoding="utf-8") as f:
        json.dump(d, f)


def wj_raw(fp):
    with open(fp, "w") as f:
        f.write("{oops")


def run(root, *args, stdin=None, env=None):
    e = dict(os.environ)
    e.pop("CCGS_AGENT", None)
    e.pop("CCGS_LOCK_MODE", None)
    e.pop("CCGS_STOP_GUARD", None)
    e.update(env or {})
    data = stdin.encode("utf-8") if isinstance(stdin, str) else stdin
    p = subprocess.run([sys.executable, LOCKS, "--root", root] + list(args), input=data,
                       capture_output=True, env=e)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


class LockTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        os.makedirs(os.path.join(self.root, ".claude"))
        os.makedirs(os.path.join(self.root, "Source", "Game"))

    def tearDown(self):
        self.tmp.cleanup()

    def test_acquire_conflict_release(self):
        f = "Source/Game/Hero.cpp"
        self.assertEqual(run(self.root, "acquire", f, "--owner", "a", "--task", "T1")[0], 0)
        rc, _, err = run(self.root, "acquire", f, "--owner", "b", "--task", "T2")
        self.assertEqual(rc, 1)
        self.assertIn("LOCKED", err)
        self.assertEqual(run(self.root, "acquire", f, "--owner", "a", "--task", "T1")[0], 0)  # renew
        self.assertEqual(run(self.root, "release", f, "--owner", "b")[0], 1)  # refused
        self.assertEqual(run(self.root, "release", f, "--owner", "a")[0], 0)
        self.assertEqual(run(self.root, "acquire", f, "--owner", "b", "--task", "T2")[0], 0)

    def test_concurrent_acquire_exactly_one_wins(self):
        f = "Source/Game/Race.cpp"
        procs = []
        for i in range(12):
            procs.append(subprocess.Popen([sys.executable, LOCKS, "--root", self.root, "acquire", f,
                                           "--owner", "agent%d" % i, "--task", "T"],
                                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True))
        codes = [p.wait() for p in procs]
        for p in procs:
            p.stdout.close(); p.stderr.close()
        self.assertEqual(codes.count(0), 1, codes)
        self.assertEqual(codes.count(1), 11, codes)

    def test_expiry_takeover_and_gc(self):
        f = "Source/Game/Old.cpp"
        run(self.root, "acquire", f, "--owner", "a", "--task", "T1")
        ld = os.path.join(self.root, "production", "locks")
        name = [n for n in os.listdir(ld) if n.endswith(".lock")][0]
        fp = os.path.join(ld, name)
        d = rj(fp)
        d["expires"] = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(minutes=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
        wj(fp, d)
        rc, out, _ = run(self.root, "list")
        self.assertNotIn("Old.cpp", out)  # expired hidden
        self.assertIn("EXPIRED", run(self.root, "list", "--all")[1])
        self.assertEqual(run(self.root, "gc", "--dry-run")[0], 0)
        self.assertTrue(os.path.exists(fp))  # dry run keeps it
        run(self.root, "gc")
        self.assertFalse(os.path.exists(fp))
        # takeover without gc
        run(self.root, "acquire", f, "--owner", "a", "--task", "T1")
        d = rj(fp); d["expires"] = "2000-01-01T00:00:00Z"; wj(fp, d)
        self.assertEqual(run(self.root, "acquire", f, "--owner", "b", "--task", "T2")[0], 0)
        self.assertEqual(rj(fp)["owner"], "b")

    def test_directory_lock_overlap(self):
        self.assertEqual(run(self.root, "acquire", "Source/Game/", "--owner", "a", "--task", "T")[0], 0)
        self.assertEqual(run(self.root, "acquire", "Source/Game/X.cpp", "--owner", "b", "--task", "T")[0], 1)
        self.assertEqual(run(self.root, "acquire", "Source/Other.cpp", "--owner", "b", "--task", "T")[0], 0)

    def test_all_or_nothing_and_outside_root(self):
        run(self.root, "acquire", "Source/Game/B.cpp", "--owner", "x", "--task", "T")
        rc, _, _ = run(self.root, "acquire", "Source/Game/A.cpp", "Source/Game/B.cpp", "--owner", "y", "--task", "T")
        self.assertEqual(rc, 1)
        self.assertEqual(run(self.root, "status", "Source/Game/A.cpp")[0], 0)  # A not left locked
        self.assertEqual(run(self.root, "acquire", "../escape.txt", "--owner", "y")[0], 2)

    def test_release_all_and_status(self):
        run(self.root, "acquire", "Source/Game/A.cpp", "Source/Game/B.cpp", "--owner", "a", "--task", "T")
        self.assertEqual(run(self.root, "status", "Source/Game/A.cpp", "--owner", "a")[0], 0)
        self.assertEqual(run(self.root, "status", "Source/Game/A.cpp", "--owner", "b")[0], 1)
        run(self.root, "release", "--all", "--owner", "a")
        self.assertIn("No live locks", run(self.root, "list")[1])

    def test_guard_hook(self):
        f = os.path.join(self.root, "Source", "Game", "G.cpp")
        run(self.root, "acquire", "Source/Game/G.cpp", "--owner", "gameplay-programmer", "--task", "T")
        ev = lambda agent: json.dumps({"tool_name": "Edit", "tool_input": {"file_path": f}, **({"agent_type": agent} if agent else {})})
        self.assertEqual(run(self.root, "guard", stdin=ev("ai-programmer"))[0], 2)      # foreign, known caller: block
        self.assertEqual(run(self.root, "guard", stdin=ev("gameplay-programmer"))[0], 0)  # owner ok
        rc, out, _ = run(self.root, "guard", stdin=ev(None))                              # unknown caller: advisory only
        self.assertEqual(rc, 0); self.assertIn("advisory", out)
        self.assertEqual(run(self.root, "guard", stdin=ev("ai-programmer"), env={"CCGS_LOCK_MODE": "off"})[0], 0)
        exempt = json.dumps({"tool_input": {"file_path": os.path.join(self.root, "production", "journal", "x.md")}, "agent_type": "ai-programmer"})
        self.assertEqual(run(self.root, "guard", stdin=exempt)[0], 0)
        self.assertEqual(run(self.root, "guard", stdin="not json")[0], 2)                 # fail-closed (v1.3.0 draft)
        free = json.dumps({"tool_input": {"file_path": os.path.join(self.root, "Source", "Free.cpp")}, "agent_type": "ai-programmer"})
        self.assertEqual(run(self.root, "guard", stdin=free, env={"CCGS_LOCK_MODE": "require"})[0], 2)

    def test_stop_guard_refuses_tool_calls_while_stop_exists(self):
        """v1.3.0 draft: while production/STOP exists identified agents (not producer) may only run kit tools / read git."""
        src = os.path.join(self.root, "Source", "Free.cpp")
        ed = lambda agent, f=src: json.dumps({"tool_name": "Edit", "tool_input": {"file_path": f}, "agent_type": agent})
        sh = lambda agent, c: json.dumps({"tool_name": "Bash", "tool_input": {"command": c}, "agent_type": agent})
        self.assertEqual(run(self.root, "guard", stdin=ed("ai-programmer"))[0], 0)                 # no STOP: allowed
        os.makedirs(os.path.join(self.root, "production"), exist_ok=True)
        open(os.path.join(self.root, "production", "STOP"), "w").close()
        rc, _, err = run(self.root, "guard", stdin=ed("ai-programmer"))
        self.assertEqual(rc, 2); self.assertIn("STOP is active", err)
        self.assertEqual(run(self.root, "guard-bash", stdin=sh("ai-programmer", "make all"))[0], 2)
        self.assertEqual(run(self.root, "guard-bash", stdin=sh("ai-programmer", "python tools/step.py status && make"))[0], 2)
        self.assertEqual(run(self.root, "guard-bash", stdin=sh("ai-programmer", "python tools/team.py gap add --title x"))[0], 0)
        self.assertEqual(run(self.root, "guard-bash", stdin=sh("ai-programmer", "git status"))[0], 0)
        self.assertEqual(run(self.root, "guard", stdin=ed("ai-programmer", os.path.join(self.root, "production", "gaps", "g.md")))[0], 0)
        self.assertEqual(run(self.root, "guard", stdin=ed("producer"))[0], 0)                      # producer resumes
        rc, out, _ = run(self.root, "guard", stdin=json.dumps({"tool_name": "Edit", "tool_input": {"file_path": src}}))
        self.assertEqual(rc, 0); self.assertIn("STOP is active", out)                            # unidentified: advisory
        self.assertEqual(run(self.root, "guard", stdin=ed("ai-programmer"), env={"CCGS_STOP_GUARD": "off"})[0], 0)

    def test_guard_quiet_by_default_heartbeat_and_warn_mode(self):
        free = json.dumps({"tool_input": {"file_path": os.path.join(self.root, "Source", "Free.cpp")}, "agent_type": "ai-programmer"})
        hb = os.path.join(self.root, "production", "locks", ".guard-heartbeat")
        self.assertFalse(os.path.exists(hb))
        rc, out, _ = run(self.root, "guard", stdin=free)
        self.assertEqual((rc, out.strip()), (0, ""))          # no lock held: silent (Donchitos#133: hook noise floods context)
        self.assertTrue(os.path.exists(hb))                    # but the run is recorded
        rc, out, _ = run(self.root, "guard", stdin=free, env={"CCGS_LOCK_MODE": "warn"})
        self.assertEqual(rc, 0); self.assertIn("No lock held", out)
        os.remove(hb)
        run(self.root, "guard-bash", stdin=json.dumps({"tool_input": {"command": "echo hi"}}))
        self.assertTrue(os.path.exists(hb))
        run(self.root, "gc")                                   # gc must not touch it
        self.assertTrue(os.path.exists(hb))

    def test_corrupt_lock_listed_and_gc(self):
        ld = os.path.join(self.root, "production", "locks"); os.makedirs(ld)
        bad = os.path.join(ld, "bad~00000000.lock"); wj_raw(bad)
        self.assertIn("CORRUPT", run(self.root, "list")[1])
        old = (dt.datetime.now().timestamp() - 3600); os.utime(bad, (old, old))
        run(self.root, "gc")
        self.assertFalse(os.path.exists(bad))


class AdversarialLockTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        os.makedirs(os.path.join(self.root, ".claude"))
        os.makedirs(os.path.join(self.root, "Source", "Game"))

    def tearDown(self):
        self.tmp.cleanup()

    def lockfiles(self):
        d = os.path.join(self.root, "production", "locks")
        return [n for n in os.listdir(d) if n.endswith(".lock")] if os.path.isdir(d) else []

    def test_backslash_and_case_are_the_same_lock(self):
        self.assertEqual(run(self.root, "acquire", "Source\\Game\\Hero.cpp", "--owner", "a", "--task", "T")[0], 0)
        self.assertEqual(run(self.root, "acquire", "source/game/HERO.CPP", "--owner", "b", "--task", "T")[0], 1)
        self.assertEqual(len(self.lockfiles()), 1)
        # b is queued on that same lock, so a's release passes it on instead of deleting it
        rc, out, _ = run(self.root, "release", "SOURCE/GAME/hero.cpp", "--owner", "a")
        self.assertEqual(rc, 0)
        self.assertIn("PASSED", out)
        self.assertEqual(len(self.lockfiles()), 1)
        self.assertEqual(run(self.root, "release", "source/game/hero.cpp", "--owner", "b")[0], 0)
        self.assertEqual(len(self.lockfiles()), 0)

    def test_polish_characters_and_spaces(self):
        p = "Source/Źródło gry/Plik z spacją żółw.cpp"
        os.makedirs(os.path.join(self.root, "Source", "Źródło gry"))
        self.assertEqual(run(self.root, "acquire", p, "--owner", "a", "--task", "T", "--purpose", "zażółć gęślą jaźń")[0], 0)
        rc, out, _ = run(self.root, "list", "--json")
        self.assertIn("żółw", json.loads(out)["locks"][0]["path"])
        ev = json.dumps({"tool_input": {"file_path": os.path.join(self.root, *p.split("/"))}, "agent_type": "b"}, ensure_ascii=False)
        self.assertEqual(run(self.root, "guard", stdin=ev)[0], 2)  # utf-8 stdin decoded correctly
        self.assertEqual(run(self.root, "status", p)[0], 1)

    def test_very_long_path(self):
        p = "Source/Game/" + "/".join(["d" * 40] * 6) + "/" + "f" * 120 + ".cpp"
        self.assertEqual(run(self.root, "acquire", p, "--owner", "a", "--task", "T")[0], 0)
        self.assertEqual(run(self.root, "acquire", p, "--owner", "b", "--task", "T")[0], 1)
        self.assertTrue(all(len(n) < 140 for n in self.lockfiles()))

    @unittest.skipUnless(os.name == "nt", "drive letters / UNC only exist on Windows")
    def test_windows_drive_and_unc_outside_root(self):
        self.assertEqual(run(self.root, "acquire", "Z:\\other\\x.cpp", "--owner", "a")[0], 2)
        self.assertEqual(run(self.root, "acquire", "\\\\server\\share\\x.cpp", "--owner", "a")[0], 2)
        inside = os.path.join(self.root, "Source", "Game", "W.cpp")
        self.assertEqual(run(self.root, "acquire", inside, "--owner", "a", "--task", "T")[0], 0)  # absolute with backslashes
        self.assertEqual(run(self.root, "acquire", "Source/Game/W.cpp", "--owner", "b", "--task", "T")[0], 1)

    def test_status_outside_root_is_clean_error(self):
        rc, _, err = run(self.root, "status", "../x")
        self.assertEqual(rc, 2)
        self.assertNotIn("Traceback", err)

    def test_ttl_clamped(self):
        run(self.root, "acquire", "Source/Game/T.cpp", "--owner", "a", "--ttl", "0")
        run(self.root, "acquire", "Source/Game/U.cpp", "--owner", "a", "--ttl", "999999")
        rows = {os.path.basename(d["path"]): d for d in json.loads(run(self.root, "list", "--json")[1])["locks"]}
        f = lambda d: (dt.datetime.strptime(d["expires"], "%Y-%m-%dT%H:%M:%SZ") - dt.datetime.strptime(d["started"], "%Y-%m-%dT%H:%M:%SZ")).total_seconds() / 60
        self.assertEqual(f(rows["T.cpp"]), 1)
        self.assertEqual(f(rows["U.cpp"]), 1440)

    def test_fresh_empty_lock_file_is_not_taken_over(self):
        ld = os.path.join(self.root, "production", "locks"); os.makedirs(ld)
        run(self.root, "acquire", "Source/Game/E.cpp", "--owner", "x", "--task", "T")
        fp = os.path.join(ld, self.lockfiles()[0])
        with open(fp, "w") as f:
            f.write("")  # a writer is "mid-write"
        self.assertEqual(run(self.root, "acquire", "Source/Game/E.cpp", "--owner", "y", "--task", "T")[0], 1)

    def test_malformed_lock_content_types(self):
        ld = os.path.join(self.root, "production", "locks"); os.makedirs(ld)
        for i, body in enumerate(['{"path": 5, "owner": "a"}', '[]', '{"path": "x", "owner": null}', 'null']):
            with open(os.path.join(ld, "m%d~0000000%d.lock" % (i, i)), "w") as f:
                f.write(body)
        rc, out, _ = run(self.root, "list")
        self.assertEqual(rc, 0)
        self.assertEqual(out.count("CORRUPT"), 4)
        self.assertEqual(run(self.root, "acquire", "Source/Game/Ok.cpp", "--owner", "a", "--task", "T")[0], 0)

    def test_concurrent_takeover_of_expired_lock_single_winner(self):
        f = "Source/Game/Dead.cpp"
        run(self.root, "acquire", f, "--owner", "old", "--task", "T")
        ld = os.path.join(self.root, "production", "locks")
        fp = os.path.join(ld, self.lockfiles()[0])
        d = rj(fp); d["expires"] = "2000-01-01T00:00:00Z"; wj(fp, d)
        procs = [subprocess.Popen([sys.executable, LOCKS, "--root", self.root, "acquire", f, "--owner", "n%d" % i, "--task", "T"],
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE) for i in range(10)]
        codes = [p.wait() for p in procs]
        for p in procs:
            p.stdout.close(); p.stderr.close()
        self.assertEqual(codes.count(0), 1, codes)
        self.assertEqual(len(self.lockfiles()), 1)

    def test_parallel_gc_never_removes_live_lock_and_never_crashes(self):
        run(self.root, "acquire", "Source/Game/Live.cpp", "--owner", "a", "--task", "T")
        for i in range(6):
            run(self.root, "acquire", "Source/Game/Old%d.cpp" % i, "--owner", "a", "--task", "T")
        ld = os.path.join(self.root, "production", "locks")
        for n in self.lockfiles():
            fp = os.path.join(ld, n)
            d = rj(fp)
            if "Old" in d["path"]:
                d["expires"] = "2000-01-01T00:00:00Z"; wj(fp, d)
        procs = [subprocess.Popen([sys.executable, LOCKS, "--root", self.root, "gc"], stdout=subprocess.PIPE, stderr=subprocess.PIPE) for _ in range(8)]
        procs += [subprocess.Popen([sys.executable, LOCKS, "--root", self.root, "acquire", "Source/Game/Live.cpp", "--owner", "a", "--task", "T"],
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE) for _ in range(4)]
        codes = [p.wait() for p in procs]
        for p in procs:
            p.stdout.close(); p.stderr.close()
        self.assertEqual(codes, [0] * 12)
        names = self.lockfiles()
        self.assertEqual(len(names), 1)
        self.assertIn("Live.cpp", rj(os.path.join(ld, names[0]))["path"])

    def test_dir_lock_vs_file_and_release_nonowner(self):
        self.assertEqual(run(self.root, "acquire", "Source/Game/A.cpp", "--owner", "a", "--task", "T")[0], 0)
        self.assertEqual(run(self.root, "acquire", "Source/Game/", "--owner", "b", "--task", "T")[0], 1)  # dir over foreign file
        self.assertEqual(run(self.root, "release", "Source/Game/A.cpp", "--owner", "b")[0], 1)
        self.assertEqual(run(self.root, "release", "Source/Game/A.cpp", "--owner", "b", "--force")[0], 0)

    def test_guard_edge_inputs(self):
        for stdin in (b"", b"[]", b"null", b'{"tool_input": []}', b'{"tool_input": {"file_path": 5}}', b'\xef\xbb\xbf{"tool_input":{}}'):
            self.assertEqual(run(self.root, "guard", stdin=stdin)[0], 0, stdin)   # well-formed, nothing to guard
        rc, _, err = run(self.root, "guard", stdin=b"\xff\xfe garbage")             # unreadable payload: fail-closed
        self.assertEqual(rc, 2)
        self.assertIn("fail-closed", err)
        self.assertEqual(run(self.root, "guard", stdin=b"\xff\xfe garbage", env={"CCGS_LOCK_MODE": "off"})[0], 0)
        missing = os.path.join(self.root, "nonexistent-root-dir")
        self.assertEqual(run(missing, "guard", stdin=b'{"tool_input":{"file_path":"x"}}')[0], 2)
        self.assertFalse(os.path.exists(missing))   # the heartbeat must not create a missing root

    def test_guard_bash_blocks_only_bulk_deletes(self):
        ev = lambda c: json.dumps({"tool_name": "Bash", "tool_input": {"command": c}})
        allowed = ["git branch -d feature/x", "git branch -D old", 'git commit -m "remove del helper, docs about find -delete"',
                   'python -c "try:\n    pass\nexcept Exception as e:\n    print(e)"', "echo x | xargs echo del", "ls | xargs grep del",
                   "git rm old.txt", "rm one.txt", "cat <<EOF\nfind . -delete\nEOF"]
        blocked = ['find . -name "*.tmp" -delete', "find Source -type f -exec rm {} \\;", "git ls-files | xargs rm -f", "ls | xargs -0 rm",
                   "cd x && find . -delete", "ls | xargs -I {} rm {}"]
        for c in allowed:
            self.assertEqual(run(self.root, "guard-bash", stdin=ev(c))[0], 0, c)
        for c in blocked:
            self.assertEqual(run(self.root, "guard-bash", stdin=ev(c))[0], 2, c)
        self.assertEqual(run(self.root, "guard-bash", stdin=ev("find . -delete"), env={"CCGS_LOCK_MODE": "off"})[0], 0)
        self.assertEqual(run(self.root, "guard-bash", stdin=b"garbage")[0], 2)  # fail-closed


class GuardBashWriteTests(unittest.TestCase):
    """v1.2.1: shell writes onto a path locked by another agent are blocked (sed -i, tee, > , >>, cp/mv, rm, PowerShell cmdlets)."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        os.makedirs(os.path.join(self.root, ".claude"))
        os.makedirs(os.path.join(self.root, "Source", "Game"))
        os.makedirs(os.path.join(self.root, "Source", "Other"))
        for f in ("Hero.cpp", "Free.cpp"):
            with open(os.path.join(self.root, "Source", "Game", f), "w") as fh:
                fh.write("x")
        self.assertEqual(run(self.root, "acquire", "Source/Game/Hero.cpp", "--owner", "gameplay-programmer", "--task", "T")[0], 0)

    def tearDown(self):
        self.tmp.cleanup()

    def bash(self, cmd, agent="ai-programmer", env=None, cwd=None):
        ev = {"tool_name": "Bash", "tool_input": {"command": cmd}}
        if agent:
            ev["agent_type"] = agent
        if cwd:
            ev["cwd"] = cwd
        return run(self.root, "guard-bash", stdin=json.dumps(ev), env=env)

    def test_blocked_writes_onto_foreign_locked_file(self):
        blocked = [
            "sed -i 's/a/b/' Source/Game/Hero.cpp", "sed -i.bak -e 's/a/b/' Source/Game/Hero.cpp", "sed -ni 's/a/b/p' Source/Game/Hero.cpp",
            "sed --in-place 's/a/b/' Source/Game/Hero.cpp", "perl -pi -e 's/a/b/' Source/Game/Hero.cpp",
            "echo x | tee Source/Game/Hero.cpp", "echo x | tee -a Source/Game/Hero.cpp", "echo x > Source/Game/Hero.cpp",
            "echo x >> Source/Game/Hero.cpp", "echo x>Source/Game/Hero.cpp", "echo x 2>/dev/null >| Source/Game/Hero.cpp", "echo x &> Source/Game/Hero.cpp",
            "cat <<EOF > Source/Game/Hero.cpp\nbody\nEOF", 'echo x > "Source/Game/Hero.cpp"', "echo x > ./Source/Game/../Game/Hero.cpp",
            "cp Source/Game/Free.cpp Source/Game/Hero.cpp", "mv Source/Game/Free.cpp Source/Game/Hero.cpp", "cp -f Source/Game/Free.cpp Source/Game/Hero.cpp",
            "mv Source/Game/Hero.cpp Source/Other/", "cp Source/Game/Free.cpp Source/Game/Hero.cpp && echo done",
            "rm Source/Game/Hero.cpp", "rm -f Source/Game/Hero.cpp", "dd if=/dev/zero of=Source/Game/Hero.cpp", "truncate -s 0 Source/Game/Hero.cpp",
            "cp -t Source/Game Source/Other/Hero.cpp", "git checkout -- Source/Game/Hero.cpp", "git restore Source/Game/Hero.cpp",
            "bash -c \"echo x > Source/Game/Hero.cpp\"", "sed -i 's/a/b/' Source/Game/*.cpp", "cp Source/Game/Free.cpp Source/Game/Hero.cpp; ls",
            "Set-Content -Path Source/Game/Hero.cpp -Value 'x'", "Add-Content Source\\Game\\Hero.cpp 'x'", "'x' | Out-File Source/Game/Hero.cpp",
            "Copy-Item Source/Game/Free.cpp -Destination Source/Game/Hero.cpp", "Remove-Item Source/Game/Hero.cpp -Force",
            "Move-Item Source/Game/Free.cpp Source/Game/Hero.cpp", "x=1 sudo tee Source/Game/Hero.cpp",
        ]
        for c in blocked:
            rc, _, err = self.bash(c)
            self.assertEqual(rc, 2, c)
            self.assertIn("gameplay-programmer", err, c)

    def test_no_false_positives_on_ordinary_commands(self):
        allowed = [
            "echo hi", "ls Source/Game", "cat Source/Game/Hero.cpp", "grep -rn Hero Source/ | head", "sed -n '1,5p' Source/Game/Hero.cpp",
            "sed 's/a/b/' Source/Game/Hero.cpp > Source/Game/Free.cpp", "sed -i 's/a/b/' Source/Game/Free.cpp", "cp Source/Game/Hero.cpp Source/Other/Hero.cpp",
            "cp Source/Game/Hero.cpp Source/Other/", "echo x > Source/Game/Free.cpp", "echo x > /dev/null", "ls 2>&1", "ls >&2", "cat Source/Game/Hero.cpp | wc -l",
            'git commit -m "touch Source/Game/Hero.cpp > nothing; sed -i foo Source/Game/Hero.cpp"', "git status", "git diff Source/Game/Hero.cpp", "git add Source/Game/Hero.cpp",
            "echo 'Source/Game/Hero.cpp' > notes.txt", 'echo "a > Source/Game/Hero.cpp"', "echo a # > Source/Game/Hero.cpp", "tee --help", "python -m pytest tests/ -q",
            "python tools/locks.py release Source/Game/Hero.cpp --owner x", "Get-Content Source/Game/Hero.cpp", "Copy-Item Source/Game/Hero.cpp Source/Other/Hero.cpp",
            "cat <<EOF\nsed -i x Source/Game/Hero.cpp\necho > Source/Game/Hero.cpp\nEOF", "mv Source/Game/Free.cpp Source/Other/", "rm Source/Game/Free.cpp",
            "diff Source/Game/Hero.cpp Source/Game/Free.cpp", "x=$(cat Source/Game/Hero.cpp)", "ls Source/Game/*.cpp", "echo a >> production/journal/x.md",
            "git branch -d x", "rm one.txt",
        ]
        for c in allowed:
            rc, out, err = self.bash(c)
            self.assertEqual((rc, err), (0, ""), c)
            self.assertNotIn("LOCK", out, c)

    def test_owner_may_edit_own_locked_file_and_lock_free_files(self):
        self.assertEqual(self.bash("sed -i 's/a/b/' Source/Game/Hero.cpp", agent="gameplay-programmer")[0], 0)
        self.assertEqual(self.bash("echo x > Source/Game/Hero.cpp", agent="gameplay-programmer")[0], 0)
        self.assertEqual(self.bash("echo x > Source/Game/New.cpp")[0], 0)

    def test_directory_lock_covers_shell_writes_below(self):
        run(self.root, "acquire", "Source/Other/", "--owner", "x-agent", "--task", "T")
        self.assertEqual(self.bash("echo x > Source/Other/New.cpp")[0], 2)
        self.assertEqual(self.bash("cp Source/Game/Free.cpp Source/Other/")[0], 2)  # lands inside the locked dir

    def test_relative_paths_use_payload_cwd(self):
        self.assertEqual(self.bash("echo x > Hero.cpp", cwd=os.path.join(self.root, "Source", "Game"))[0], 2)
        self.assertEqual(self.bash("echo x > Hero.cpp", cwd=os.path.join(self.root, "Source", "Other"))[0], 0)

    def test_unknown_caller_is_advisory_only_and_says_so(self):
        rc, out, err = self.bash("sed -i 's/a/b/' Source/Game/Hero.cpp", agent=None)
        self.assertEqual((rc, err), (0, ""))
        self.assertIn("advisory only", out)
        self.assertIn("NOT blocked", out)
        self.assertEqual(self.bash("echo x > Source/Game/Hero.cpp", agent=None, env={"CCGS_AGENT": "ai-programmer"})[0], 2)  # env identifies the caller

    def test_modes_and_failopen(self):
        c = "echo x > Source/Game/Hero.cpp"
        self.assertEqual(self.bash(c, env={"CCGS_LOCK_MODE": "off"})[0], 0)
        rc, out, _ = self.bash(c, env={"CCGS_LOCK_MODE": "warn"})
        self.assertEqual(rc, 0); self.assertIn("advisory only", out)
        for stdin in (b"", b"{}", b'{"tool_input": {"command": 5}}', b'{"tool_input": {"command": "echo \'unterminated"}}'):
            self.assertEqual(run(self.root, "guard-bash", stdin=stdin)[0], 0, stdin)
        self.assertEqual(run(self.root, "guard-bash", stdin=b"garbage")[0], 2)  # fail-closed (v1.3.0 draft)
        missing = os.path.join(self.root, "nonexistent-root-dir")
        self.assertEqual(run(missing, "guard-bash", stdin=json.dumps({"tool_input": {"command": "echo x > a"}, "agent_type": "a"}))[0], 2)
        self.assertFalse(os.path.exists(missing))

    def test_bulk_delete_block_unchanged(self):
        self.assertEqual(self.bash("find . -name '*.tmp' -delete")[0], 2)

    def test_polish_path_in_shell_write(self):
        os.makedirs(os.path.join(self.root, "Source", "Źródło gry"))
        p = "Source/Źródło gry/Plik żółw.cpp"
        run(self.root, "acquire", p, "--owner", "x-agent", "--task", "T")
        self.assertEqual(self.bash('echo x > "%s"' % p)[0], 2)
        self.assertEqual(self.bash('echo x > "Source/Źródło gry/Inny.cpp"')[0], 0)


class GuardGapsV130(unittest.TestCase):
    """v1.3.0 draft: fail-closed guards, git force/reset/clean, $(...)/backticks, python -c & co., cmd /c, MCP write tools."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        os.makedirs(os.path.join(self.root, ".claude"))
        os.makedirs(os.path.join(self.root, "Source", "Game"))
        with open(os.path.join(self.root, "Source", "Game", "Hero.cpp"), "w") as fh:
            fh.write("x")
        self.assertEqual(run(self.root, "acquire", "Source/Game/Hero.cpp", "--owner", "gameplay-programmer", "--task", "T")[0], 0)

    def tearDown(self):
        self.tmp.cleanup()

    def bash(self, cmd, agent="ai-programmer", env=None):
        ev = {"tool_name": "Bash", "tool_input": {"command": cmd}}
        if agent:
            ev["agent_type"] = agent
        return run(self.root, "guard-bash", stdin=json.dumps(ev), env=env)

    def test_dangerous_git_always_blocked(self):
        for c in ("git push --force", "git push -f origin main", "cd x && git push origin +main", "git -C repo push --force-with-lease",
                  "git push -uf origin x", "git push --mirror", "git reset --hard HEAD~1", "git clean -fdx", "git clean --force",
                  "bash -c 'git push -f'", "echo $(git reset --hard)", "echo `git clean -xdf`", "pwsh -Command git push --force",
                  "cmd /c git reset --hard"):
            rc, _, err = self.bash(c, agent=None)  # no identity needed, like the bulk-delete block
            self.assertEqual(rc, 2, c)
            self.assertIn("BLOCKED", err, c)
        for c in ("git push origin main", "git push", "git clean -n", "git reset --soft HEAD~1", "git branch -f x y",
                  "git commit -m 'never git push --force'", 'git log --grep "reset --hard"'):
            self.assertEqual(self.bash(c, agent=None)[0], 0, c)
        self.assertEqual(self.bash("git push --force", env={"CCGS_LOCK_MODE": "off"})[0], 0)

    def test_command_substitution_and_backticks(self):
        for c in ("echo $(rm Source/Game/Hero.cpp)", 'echo "$(sed -i s/a/b/ Source/Game/Hero.cpp)"', "x=`truncate -s0 Source/Game/Hero.cpp`",
                  "echo `echo y > Source/Game/Hero.cpp`"):
            self.assertEqual(self.bash(c)[0], 2, c)
        for c in ("x=$(cat Source/Game/Hero.cpp)", "echo `date`", "echo '$(rm Source/Game/Hero.cpp)'"):
            self.assertEqual(self.bash(c)[0], 0, c)

    def test_inline_interpreter_writes(self):
        blocked = ['python -c "open(\'Source/Game/Hero.cpp\', \'w\').write(\'x\')"',
                   "python3 -c \"import os; os.remove('Source/Game/Hero.cpp')\"",
                   "py -c \"import pathlib; pathlib.Path('Source/Game/Hero.cpp').write_text('x')\"",
                   "python -c \"import shutil; shutil.rmtree('Source/Game')\"",
                   "node -e \"require('fs').writeFileSync('Source/Game/Hero.cpp', 'x')\"",
                   "perl -e \"unlink 'Source/Game/Hero.cpp'\""]
        run(self.root, "acquire", "Source/Game/", "--owner", "gameplay-programmer", "--task", "T")
        for c in blocked:
            self.assertEqual(self.bash(c)[0], 2, c)
        for c in ("python -c \"print(open('Source/Game/Hero.cpp').read())\"", "python -c \"import os; print(os.getcwd())\"",
                  "python -c \"open('Source/Free.cpp', 'w').write('x')\"", "node -e \"console.log(1)\""):
            self.assertEqual(self.bash(c)[0], 0, c)

    def test_recursive_delete_of_a_dir_holding_a_foreign_locked_file(self):
        for c in ("rm -rf Source/Game/", "rm -rf Source/Game", "rm -r Source", "Remove-Item -Recurse -Force Source/Game", "rmdir /s /q Source\\Game",
                  "mv Source/Game Source/Old", "python -c \"import shutil; shutil.rmtree('Source/Game')\""):
            self.assertEqual(self.bash(c)[0], 2, c)
        self.assertEqual(self.bash("rm -rf Source/Other")[0], 0)

    def test_mcp_write_tools_and_notebook(self):
        hero = os.path.join(self.root, "Source", "Game", "Hero.cpp")
        for ev in ({"tool_name": "mcp__filesystem__write_file", "tool_input": {"path": hero, "content": "x"}},
                   {"tool_name": "mcp__filesystem__move_file", "tool_input": {"source": hero, "destination": os.path.join(self.root, "x.cpp")}},
                   {"tool_name": "NotebookEdit", "tool_input": {"notebook_path": hero}}):
            ev["agent_type"] = "ai-programmer"
            self.assertEqual(run(self.root, "guard", stdin=json.dumps(ev))[0], 2, ev["tool_name"])
        free = {"tool_name": "mcp__filesystem__write_file", "tool_input": {"path": os.path.join(self.root, "Source", "Free.cpp")}, "agent_type": "a"}
        self.assertEqual(run(self.root, "guard", stdin=json.dumps(free))[0], 0)
        plain = {"tool_name": "Write", "tool_input": {"path": hero}, "agent_type": "a"}  # 'path' counts only for mcp__ tools
        self.assertEqual(run(self.root, "guard", stdin=json.dumps(plain))[0], 0)

    def test_internal_error_is_fail_closed(self):
        import io
        import types
        sys.path.insert(0, HERE)
        import locks as LK
        orig, orig_in = LK.evaluate, sys.stdin

        def boom(*a, **k):
            raise RuntimeError("simulated crash")
        try:
            LK.evaluate = boom
            for fn, payload in ((LK.cmd_guard, {"tool_name": "Edit", "tool_input": {"file_path": os.path.join(self.root, "Source", "Game", "Hero.cpp")}}),
                                (LK.cmd_guard_bash, {"tool_name": "Bash", "tool_input": {"command": "echo x > Source/Game/Hero.cpp"}})):
                sys.stdin = types.SimpleNamespace(isatty=lambda: False, buffer=io.BytesIO(json.dumps(payload).encode()))
                err = io.StringIO()
                old_err, sys.stderr = sys.stderr, err
                try:
                    rc = fn(types.SimpleNamespace(root=self.root))
                finally:
                    sys.stderr = old_err
                self.assertEqual(rc, 2, fn.__name__)
                self.assertIn("simulated crash", err.getvalue())
        finally:
            LK.evaluate, sys.stdin = orig, orig_in


class ProtectedPathsTests(unittest.TestCase):
    """v1.2.1: project-neutral default protected paths (secrets, key files, .git internals, others' lock records)."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        os.makedirs(os.path.join(self.root, ".claude"))

    def tearDown(self):
        self.tmp.cleanup()

    def edit(self, rel, agent="ai-programmer", env=None):
        ev = {"tool_name": "Write", "tool_input": {"file_path": os.path.join(self.root, *rel.split("/"))}}
        if agent:
            ev["agent_type"] = agent
        return run(self.root, "guard", stdin=json.dumps(ev), env=env)

    def test_default_list_is_not_empty_and_neutral(self):
        rc, out, _ = run(self.root, "protected")
        self.assertEqual(rc, 0)
        for p in (".env", "*.pem", "secrets/", ".git/"):
            self.assertIn(p, out)
        personal = r"(?i)[a-z]:\\|/users/|home/|" + "|".join(["desk" + "top", "mar" + "ci", "prote" + "usz"])  # no literal names in the source
        self.assertNotRegex(out, personal)
        import locks
        for p in locks.PROTECTED_DEFAULT + locks.PROTECTED_SAFE:
            self.assertNotRegex(p, personal)

    def test_defaults_match(self):
        yes = [".env", "app/.env", ".env.production", "config/server.pem", "keys/a.key", "secrets/x.txt", "a/secrets/x.txt", ".git/config", ".git/hooks/pre-commit",
               "sub/.git/config", "id_rsa", "home/.ssh/id_ed25519", "credentials.json", "certs/site.pfx", "Secrets/Prod.json", "service-account-prod.json"]
        no = [".env.example", "docs/.env.sample", "key.txt", "src/environment.cpp", "Source/Game/Hero.cpp", "docs/secretsanta.md", ".gitignore", ".github/workflows/ci.yml",
              "id_rsa.pub", "monkey.cpp", "production/journal/2026-01-01.md", "Content/keyboard.uasset"]
        for p in yes:
            self.assertEqual(run(self.root, "protected", p)[0], 1, p)
        for p in no:
            self.assertEqual(run(self.root, "protected", p)[0], 0, p)

    def test_guard_blocks_known_caller_and_explicit_lock_allows(self):
        rc, _, err = self.edit(".env")
        self.assertEqual(rc, 2); self.assertIn("PROTECTED", err)
        self.assertEqual(self.edit(".git/config")[0], 2)  # protected wins over the exempt prefix
        self.assertEqual(self.edit("Source/App.cpp")[0], 0)
        self.assertEqual(self.edit(".env.example")[0], 0)
        self.assertEqual(run(self.root, "acquire", ".env", "--owner", "ai-programmer", "--task", "T")[0], 0)
        self.assertEqual(self.edit(".env")[0], 0)  # explicit intent: own lock
        self.assertEqual(self.edit(".env", agent="qa-lead")[0], 2)  # someone else
        rc, _, err = self.edit(".env", env={"CCGS_PROTECTED_MODE": "off"}, agent="qa-lead")
        self.assertEqual(rc, 2); self.assertIn("LOCK:", err)  # protection off, but the foreign lock still blocks
        run(self.root, "release", ".env", "--owner", "ai-programmer")
        self.assertEqual(self.edit(".env", env={"CCGS_PROTECTED_MODE": "off"}, agent="qa-lead")[0], 0)

    def test_unknown_caller_advisory_only(self):
        rc, out, err = self.edit(".env", agent=None)
        self.assertEqual((rc, err), (0, ""))
        self.assertIn("advisory only", out); self.assertIn("PROTECTED", out)
        self.assertEqual(self.edit(".env", agent=None, env={"CCGS_AGENT": "qa-lead"})[0], 2)
        self.assertEqual(self.edit(".env", env={"CCGS_LOCK_MODE": "off"})[0], 0)
        rc, out, _ = self.edit(".env", env={"CCGS_LOCK_MODE": "warn"})
        self.assertEqual(rc, 0); self.assertIn("PROTECTED", out)

    def test_project_file_adds_and_relaxes(self):
        d = os.path.join(self.root, "production", "team"); os.makedirs(d)
        with open(os.path.join(d, "protected-paths.txt"), "w", encoding="utf-8") as f:
            f.write("# project additions\nConfig/DefaultEngine.ini\n!*.key\n!.env.local\nbuild/\n")
        self.assertEqual(self.edit("Config/DefaultEngine.ini")[0], 2)
        self.assertEqual(self.edit("Config/DefaultGame.ini")[0], 0)
        self.assertEqual(self.edit("keys/a.key")[0], 0)      # default removed
        self.assertEqual(self.edit("keys/a.pem")[0], 2)
        self.assertEqual(self.edit(".env.local")[0], 0)      # exception
        self.assertEqual(self.edit("build/out/x.o")[0], 2)

    def test_shell_writes_to_protected_paths(self):
        ev = lambda c, agent="ai-programmer": json.dumps({"tool_input": {"command": c}, "agent_type": agent})
        for c in ("echo KEY=1 >> .env", "echo x | tee secrets/token.txt", "sed -i 's/a/b/' .env", "cp backup.txt .env", "echo x > .git/HEAD", "mv a.txt certs/site.pem"):
            rc, _, err = run(self.root, "guard-bash", stdin=ev(c))
            self.assertEqual(rc, 2, c); self.assertIn("PROTECTED", err, c)
        for c in ("cat .env.example", "echo x > .env.example", "git add .gitignore", "echo x > docs/environment.md", "git commit -m 'update .env handling'"):
            self.assertEqual(run(self.root, "guard-bash", stdin=ev(c))[0], 0, c)

    def test_other_agents_lock_record_is_protected(self):
        run(self.root, "acquire", "Source/A.cpp", "--owner", "a-agent", "--task", "T")
        ld = os.path.join(self.root, "production", "locks")
        name = [n for n in os.listdir(ld) if n.endswith(".lock")][0]
        rel = "production/locks/" + name
        self.assertEqual(self.edit(rel, agent="b-agent")[0], 2)
        self.assertEqual(self.edit(rel, agent="a-agent")[0], 0)
        ev = json.dumps({"tool_input": {"command": "rm %s" % rel}, "agent_type": "b-agent"})
        self.assertEqual(run(self.root, "guard-bash", stdin=ev)[0], 2)
        self.assertEqual(self.edit("production/locks/new~00000000.lock", agent="b-agent")[0], 0)  # no foreign record: nothing to protect


class ConcurrencyTests(unittest.TestCase):
    """Queue, pass-on-release, expiry without promotion, snapshot rollback, pre-merge, Polish board."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        os.makedirs(os.path.join(self.root, ".claude"))
        os.makedirs(os.path.join(self.root, "Source", "Game"))

    def tearDown(self):
        self.tmp.cleanup()

    def locks_json(self):
        return json.loads(run(self.root, "list", "--json")[1])["locks"]

    def test_conflict_still_says_locked_and_queues(self):
        f = "Source/Game/Q.cpp"
        self.assertEqual(run(self.root, "acquire", f, "--owner", "a", "--task", "T1")[0], 0)
        rc, _, err = run(self.root, "acquire", f, "--owner", "b", "--task", "T2")
        self.assertEqual(rc, 1)
        self.assertIn("LOCKED", err)
        self.assertIn("QUEUED b behind a", err)
        self.assertEqual(run(self.root, "acquire", f, "--owner", "a", "--task", "T1")[0], 0)  # renew keeps the queue
        self.assertEqual([x["agent"] for x in self.locks_json()[0]["queue"]], ["b"])
        rc, _, err = run(self.root, "acquire", f, "--owner", "b", "--task", "T2")
        self.assertEqual(rc, 1)
        self.assertEqual(len(self.locks_json()[0]["queue"]), 1)  # the same waiter is not queued twice

    def test_release_passes_queue_and_empty_queue_stays_free(self):
        f = "Source/Game/Q.cpp"
        run(self.root, "acquire", f, "--owner", "a", "--task", "T1")
        run(self.root, "acquire", f, "--owner", "b", "--task", "T2")
        run(self.root, "acquire", f, "--owner", "c", "--task", "T3")
        rc, out, _ = run(self.root, "release", f, "--owner", "a")
        self.assertEqual(rc, 0)
        self.assertIn("PASSED %s to b" % f, out)
        row = self.locks_json()[0]
        self.assertEqual(row["owner"], "b")
        self.assertEqual([x["agent"] for x in row["queue"]], ["c"])
        run(self.root, "release", f, "--owner", "b")
        run(self.root, "release", f, "--owner", "c")
        self.assertIn("No live locks", run(self.root, "list")[1])
        rc, out, _ = run(self.root, "acquire", "Source/Game/Solo.cpp", "--owner", "a", "--task", "T")
        self.assertEqual(rc, 0)
        rc, out, _ = run(self.root, "release", "Source/Game/Solo.cpp", "--owner", "a")
        self.assertIn("RELEASED", out)
        self.assertNotIn("PASSED", out)
        self.assertIn("No live locks", run(self.root, "list")[1])

    def test_expiry_does_not_promote_the_queue(self):
        f = "Source/Game/Q.cpp"
        run(self.root, "acquire", f, "--owner", "a", "--task", "T1")
        self.assertEqual(run(self.root, "acquire", f, "--owner", "b", "--task", "T2")[0], 1)
        ld = os.path.join(self.root, "production", "locks")
        fp = os.path.join(ld, [n for n in os.listdir(ld) if n.endswith(".lock")][0])
        d = rj(fp)
        d["expires"] = "2000-01-01T00:00:00Z"
        wj(fp, d)
        run(self.root, "gc")
        self.assertIn("No live locks", run(self.root, "list")[1])
        self.assertEqual(run(self.root, "status", f)[0], 0)
        owners = [row["owner"] for row in self.locks_json()]
        self.assertNotIn("b", owners)

    def test_rollback_restores_snapshot_and_refuses_the_other_owner(self):
        rel = "Source/Game/Note.txt"
        fp = os.path.join(self.root, "Source", "Game", "Note.txt")
        with open(fp, "w", encoding="utf-8", newline="\n") as f:
            f.write("old\n")
        self.assertEqual(run(self.root, "acquire", rel, "--owner", "a", "--task", "T")[0], 0)
        with open(fp, "w", encoding="utf-8", newline="\n") as f:
            f.write("new\n")
        cid = run(self.root, "changes")[1].split()[0]
        rc, _, err = run(self.root, "rollback", cid, "--owner", "b")
        self.assertEqual(rc, 1, err)
        with open(fp, encoding="utf-8") as f:
            self.assertEqual(f.read(), "new\n")
        self.assertEqual(run(self.root, "rollback", cid, "--owner", "a")[0], 0)
        with open(fp, encoding="utf-8") as f:
            self.assertEqual(f.read(), "old\n")
        self.assertEqual(run(self.root, "rollback", cid, "--owner", "a")[0], 1)

    def test_rollback_of_a_missing_file_removes_only_that_file(self):
        rel = "Source/Game/New.txt"
        self.assertEqual(run(self.root, "acquire", rel, "--owner", "a", "--task", "T")[0], 0)
        fp = os.path.join(self.root, "Source", "Game", "New.txt")
        with open(fp, "w", encoding="utf-8") as f:
            f.write("created after acquire\n")
        cid = run(self.root, "changes")[1].split()[0]
        self.assertEqual(run(self.root, "rollback", cid, "--owner", "a")[0], 0)
        self.assertFalse(os.path.exists(fp))

    def test_binary_has_no_snapshot(self):
        rel = "Source/Game/Blob.bin"
        fp = os.path.join(self.root, "Source", "Game", "Blob.bin")
        with open(fp, "wb") as f:
            f.write(b"a\0b")
        self.assertEqual(run(self.root, "acquire", rel, "--owner", "a", "--task", "T")[0], 0)
        text = run(self.root, "changes")[1]
        self.assertIn("binary", text)
        cid = text.split()[0]
        self.assertEqual(run(self.root, "rollback", cid, "--owner", "a")[0], 1)
        with open(fp, "rb") as f:
            self.assertEqual(f.read(), b"a\0b")

    def test_pre_merge_blocks_a_foreign_lock_only(self):
        f = "Source/Game/Merge.cpp"
        run(self.root, "acquire", f, "--owner", "a", "--task", "T")
        self.assertEqual(run(self.root, "pre-merge", f, "--owner", "a")[0], 0)
        rc, _, err = run(self.root, "pre-merge", f, "--owner", "b")
        self.assertEqual(rc, 1)
        self.assertIn("PRE-MERGE BLOCKED", err)
        self.assertIn("LOCK", err)
        run(self.root, "release", f, "--owner", "a")
        self.assertEqual(run(self.root, "pre-merge", f, "--owner", "b")[0], 0)

    def test_failed_acquire_does_not_keep_the_undone_change(self):
        run(self.root, "acquire", "Source/Game/B.cpp", "--owner", "x", "--task", "T")
        self.assertEqual(run(self.root, "acquire", "Source/Game/A.cpp", "Source/Game/B.cpp", "--owner", "y", "--task", "T")[0], 1)
        self.assertNotIn("A.cpp", run(self.root, "changes")[1])
        self.assertEqual(run(self.root, "status", "Source/Game/A.cpp")[0], 0)

    def test_board_matches_the_example_states(self):
        os.makedirs(os.path.join(self.root, "production", "team"))
        wj(os.path.join(self.root, "production", "team", "hierarchy.json"), {
            "agents": {
                "narrative-director": {"tier": 2, "owns": ["design/narrative/"], "reports_to": ["creative-director"]},
                "lead-programmer": {"tier": 2, "owns": ["src/"], "reports_to": ["technical-director"]},
                "level-designer": {"tier": 3, "owns": ["design/levels/"], "reports_to": ["game-designer"]},
                "ai-programmer": {"tier": 3, "owns": ["src/ai/"], "reports_to": ["lead-programmer"]},
            }
        })
        self.assertEqual(run(self.root, "acquire", "NPC_Controller.cpp", "--owner", "ai-programmer", "--task", "T")[0], 0)
        self.assertEqual(run(self.root, "acquire", "WorldManager.cpp", "--owner", "lead-programmer", "--task", "T", "--state", "locked")[0], 0)
        self.assertEqual(run(self.root, "acquire", "Sector_01.json", "--owner", "level-designer", "--task", "T")[0], 0)
        rc, out, err = run(self.root, "board", "design/narrative/Proteus_Lore.md")
        self.assertEqual(rc, 0, err)

        def row(name):
            for line in out.splitlines():
                if name in line:
                    return line
            self.fail(name + " missing from\n" + out)

        self.assertIn("Plik", out)
        self.assertIn("Właściciel", out)
        self.assertIn("Stan", out)
        self.assertIn("AI Programmer", row("NPC_Controller.cpp"))
        self.assertIn("Edycja", row("NPC_Controller.cpp"))
        self.assertNotIn("Zablokowany", row("NPC_Controller.cpp"))
        self.assertIn("Lead Programmer", row("WorldManager.cpp"))
        self.assertIn("Zablokowany", row("WorldManager.cpp"))
        self.assertIn("Level Designer", row("Sector_01.json"))
        self.assertIn("Edycja", row("Sector_01.json"))
        lore = row("Proteus_Lore.md")
        self.assertIn("Narrative Director", lore)
        self.assertIn("Wolny", lore)
        self.assertFalse(os.path.exists(os.path.join(self.root, "NPC_Controller.cpp")))


if __name__ == "__main__":
    unittest.main(verbosity=2)
