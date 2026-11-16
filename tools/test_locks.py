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
        self.assertEqual(run(self.root, "guard", stdin="not json")[0], 0)                 # fail-open
        free = json.dumps({"tool_input": {"file_path": os.path.join(self.root, "Source", "Free.cpp")}, "agent_type": "ai-programmer"})
        self.assertEqual(run(self.root, "guard", stdin=free, env={"CCGS_LOCK_MODE": "require"})[0], 2)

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
        for stdin in (b"", b"\xff\xfe garbage", b"[]", b"null", b'{"tool_input": []}', b'{"tool_input": {"file_path": 5}}', b'\xef\xbb\xbf{"tool_input":{}}'):
            self.assertEqual(run(self.root, "guard", stdin=stdin)[0], 0, stdin)
        self.assertEqual(run("/nonexistent-root-dir", "guard", stdin=b'{"tool_input":{"file_path":"x"}}')[0], 0)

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
        self.assertEqual(run(self.root, "guard-bash", stdin=b"garbage")[0], 0)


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
