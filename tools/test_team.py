#!/usr/bin/env python3
"""Tests for tools/team.py, tools/team-init.py and the hook scripts. Temp sandboxes only.
Usage: python tools/test_team.py"""
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
TEAM = os.path.join(HERE, "team.py")
INIT = os.path.join(HERE, "team-init.py")
BASH = shutil.which("bash")
if os.name == "nt" and os.path.isfile(r"C:\Program Files\Git\bin\bash.exe"):
    BASH = r"C:\Program Files\Git\bin\bash.exe"


def py(script, *args, cwd=None, stdin=None, env=None):
    e = dict(os.environ)
    e.pop("CCGS_AGENT", None)
    e.update(env or {})
    p = subprocess.run([sys.executable, script] + list(args), capture_output=True, cwd=cwd, env=e,
                       input=stdin.encode("utf-8") if isinstance(stdin, str) else stdin)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def wf(fp, text, mode="w"):
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    with open(fp, mode, encoding=None if "b" in mode else "utf-8", newline="" if "b" not in mode else None) as f:
        f.write(text)


def jl(fp):
    with open(fp, encoding="utf-8") as f:
        return json.load(f)


def rf(fp):
    with open(fp, encoding="utf-8", newline="") as f:
        return f.read()


AGENTS = ["producer", "creative-director", "technical-director", "lead-programmer", "gameplay-programmer", "qa-lead", "qa-tester"]


def make_project(root, agents=AGENTS):
    for a in agents:
        wf(os.path.join(root, ".claude", "agents", a + ".md"), "---\nname: %s\ndescription: \"Test %s\"\n---\nbody\n" % (a, a))
    os.makedirs(os.path.join(root, "production", "team"), exist_ok=True)
    shutil.copy(os.path.join(KIT, "production", "team", "hierarchy.json"), os.path.join(root, "production", "team", "hierarchy.json"))
    for d in ("handoffs", "reviews", "gaps", "journal"):
        os.makedirs(os.path.join(root, "production", d), exist_ok=True)
        t = os.path.join(KIT, "production", d, "_TEMPLATE.md")
        if os.path.exists(t):
            shutil.copy(t, os.path.join(root, "production", d, "_TEMPLATE.md"))


class TeamTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="team test ")  # space in path on purpose
        self.root = self.tmp.name
        make_project(self.root)
        self.t = lambda *a, **k: py(TEAM, "--root", self.root, *a, **k)
        self.assertEqual(self.t("workspaces")[0], 0)

    def tearDown(self):
        self.tmp.cleanup()

    def journal(self, date):
        return rf(os.path.join(self.root, "production", "journal", date + ".md"))

    def test_parallel_journal_loses_nothing(self):
        procs = [subprocess.Popen([sys.executable, TEAM, "--root", self.root, "journal", AGENTS[i % 4], "entry %d" % i, "--kind", "done", "--date", "2026-03-02"],
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE) for i in range(25)]
        codes = [p.wait() for p in procs]
        for p in procs:
            p.stdout.close(); p.stderr.close()
        self.assertEqual(codes, [0] * 25)
        text = self.journal("2026-03-02")
        for i in range(25):
            self.assertIn("entry %d\n" % i, text + "\n")
        self.assertEqual(text.count("- [done]"), 25)

    def test_parallel_gap_add_unique_numbers(self):
        procs = [subprocess.Popen([sys.executable, TEAM, "--root", self.root, "gap", "add", "--title", "missing thing %d" % i, "--owner", "producer", "--by", "qa-tester"],
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE) for i in range(25)]
        codes = [p.wait() for p in procs]
        for p in procs:
            p.stdout.close(); p.stderr.close()
        self.assertEqual(codes, [0] * 25)
        names = [n for n in os.listdir(os.path.join(self.root, "production", "gaps")) if n.startswith("GAP-")]
        self.assertEqual(len(names), 25)
        self.assertEqual(len({n[:7] for n in names}), 25)

    def test_parallel_gap_dedupe_same_title(self):
        procs = [subprocess.Popen([sys.executable, "-c", "import sys; sys.path.insert(0, %r); import team; team.gap_add(%r, 'l', 'producer', 'x', 'same title', 'n', quiet=True, dedupe=True)" % (HERE, self.root)],
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE) for _ in range(10)]
        [p.wait() for p in procs]
        for p in procs:
            p.stdout.close(); p.stderr.close()
        self.assertEqual(len([n for n in os.listdir(os.path.join(self.root, "production", "gaps")) if n.startswith("GAP-")]), 1)

    def test_day_rollover_and_index(self):
        self.t("journal", "producer", "late", "--kind", "done", "--date", "2026-03-02")
        self.t("journal", "producer", "early", "--kind", "next", "--date", "2026-03-03")
        idx = rf(os.path.join(self.root, "production", "journal", "_INDEX.md"))
        self.assertLess(idx.index("2026-03-03"), idx.index("2026-03-02"))

    def test_memory_weekend_gap_and_missing_yesterday(self):
        self.assertIn("No earlier journal", self._memory("2026-03-09"))  # no journal at all
        self.t("journal", "qa-lead", "friday work", "--kind", "done", "--date", "2026-03-06")  # Friday
        mem = self._memory("2026-03-09")  # Monday
        self.assertIn("source_journal: 2026-03-06", mem)
        self.assertIn("days_since_source: 3", mem)
        self.assertIn("friday work", mem)
        self.assertIn("no journal for the 2 day", mem)
        mem2 = self._memory("2026-03-07")  # next day: no gap note
        self.assertNotIn("NOTE: no journal", mem2)

    def _memory(self, date):
        self.assertEqual(self.t("memory", "--date", date)[0], 0)
        return rf(os.path.join(self.root, "production", "memory", "previous-day.md"))

    def test_unicode_everywhere(self):
        self.assertEqual(self.t("journal", "producer", "Zażółć gęślą jaźń — „test”", "--kind", "decision", "--date", "2026-03-02")[0], 0)
        self.assertIn("Zażółć gęślą jaźń", self.journal("2026-03-02"))
        rc, out, err = self.t("msg", "--from", "producer", "--to", "qa-lead", "--subject", "Zażółć: temat\nz nową linią", "--body", "Treść ąęć")
        self.assertEqual(rc, 0, err)
        rc, out, _ = self.t("inbox", "qa-lead")
        self.assertIn("Treść ąęć", out)
        self.assertEqual(self.t("gap", "add", "--title", "Brak danych: żółć", "--owner", "qa-lead", "--by", "producer", "--need", "ąę")[0], 0)
        self.assertEqual(self.t("handoff", "new", "--from", "producer", "--to", "qa-lead", "--slug", "zażółć", "--task", "T-ł")[0], 0)
        self.assertEqual(self.t("review", "new", "--from", "qa-tester", "--slug", "żółw", "--subject", "Przegląd ą")[0], 0)
        for sub in ("handoffs", "reviews", "gaps"):
            for n in os.listdir(os.path.join(self.root, "production", sub)):
                if not n.startswith("_"):
                    rf(os.path.join(self.root, "production", sub, n))  # valid utf-8
        # front matter survives the multi-line subject
        msgs = os.listdir(os.path.join(self.root, "production", "team", "qa-lead", "inbox"))
        txt = rf(os.path.join(self.root, "production", "team", "qa-lead", "inbox", [m for m in msgs if m.endswith(".md")][0]))
        self.assertTrue(txt.startswith("---\n") and txt.count("\n---\n") >= 1)

    def test_path_traversal_and_bad_input_rejected(self):
        self.assertEqual(self.t("journal", "../evil", "x")[0], 2)
        self.assertEqual(self.t("journal", "producer", "x", "--date", "../../x")[0], 2)
        self.assertEqual(self.t("journal", "producer", "x", "--date", "2026-13-45")[0], 2)
        self.assertEqual(self.t("memory", "--date", "garbage")[0], 2)
        self.assertEqual(self.t("msg", "--from", "producer", "--to", "../x", "--subject", "s", "--body", "b")[0], 2)
        self.assertEqual(self.t("inbox", "../x")[0], 2)
        self.assertFalse(os.path.exists(os.path.join(os.path.dirname(self.root), "evil")))

    def test_handoff_unknown_agent_and_no_overwrite(self):
        self.assertEqual(self.t("handoff", "new", "--from", "producer", "--to", "nobody", "--slug", "x")[0], 2)
        for _ in range(3):
            self.assertEqual(self.t("review", "new", "--from", "qa-tester", "--slug", "same")[0], 0)
            self.assertEqual(self.t("handoff", "new", "--from", "producer", "--to", "qa-lead", "--slug", "same")[0], 0)
        d = os.path.join(self.root, "production")
        self.assertEqual(len([n for n in os.listdir(os.path.join(d, "reviews")) if n.startswith("RV-")]), 3)
        self.assertEqual(len([n for n in os.listdir(os.path.join(d, "handoffs")) if n.startswith("HO-")]), 3)

    def test_set_status_and_lists(self):
        self.t("gap", "add", "--title", "g1", "--owner", "producer", "--by", "qa-tester")
        self.assertEqual(self.t("gap", "set", "GAP-001", "filled", "--source", "user")[0], 0)
        self.assertIn("filled", self.t("gap", "list")[1])
        self.assertEqual(self.t("gap", "set", "GAP-001", "bogus")[0], 2)
        self.assertEqual(self.t("gap", "set", "GAP-999", "open")[0], 2)

    def test_missing_dirs_do_not_crash(self):
        shutil.rmtree(os.path.join(self.root, "production", "gaps"))
        shutil.rmtree(os.path.join(self.root, "production", "journal"))
        for cmd in (("status",), ("gap", "list"), ("handoff", "list"), ("review", "list"), ("index",), ("memory",), ("brief", "--refresh"), ("inbox", "producer")):
            self.assertEqual(self.t(*cmd)[0], 0, cmd)
        self.assertEqual(py(TEAM, "--root", tempfile.gettempdir(), "brief")[0], 0)  # no production/team at all

    def test_corrupt_hierarchy_json_warns_not_crashes(self):
        wf(os.path.join(self.root, "production", "team", "hierarchy.json"), "{broken")
        rc, out, err = self.t("workspaces", "--refresh")
        self.assertEqual(rc, 0)
        self.assertIn("not valid JSON", err)
        self.assertEqual(self.t("validate")[0], 1)

    def test_validate_real_hierarchy(self):
        rc, out, _ = py(TEAM, "--root", KIT, "validate")
        if os.path.isdir(os.path.join(KIT, ".claude", "agents")):
            self.assertEqual(rc, 0, out)
        h = jl(os.path.join(KIT, "production", "team", "hierarchy.json"))["agents"]
        for n, v in h.items():
            self.assertEqual(len(v["reports_to"]), 1, n)
            self.assertNotEqual(v["reviewer"], n)
            self.assertNotEqual(v["peer_reviewer"], n)
            self.assertNotEqual(v["peer_reviewer"], v["reviewer"], n)

    def test_validate_catches_breakage(self):
        fp = os.path.join(self.root, "production", "team", "hierarchy.json")
        h = jl(fp)

        def broken(mut):
            d = json.loads(json.dumps(h)); mut(d["agents"])
            with open(fp, "w", encoding="utf-8") as f:
                json.dump(d, f)
            return self.t("validate")
        self.assertEqual(self.t("validate")[0], 0, self.t("validate")[1])
        self.assertEqual(broken(lambda a: a["qa-tester"].update(reports_to=["qa-lead", "producer"]))[0], 1)
        self.assertEqual(broken(lambda a: a["qa-tester"].update(reviewer="qa-tester"))[0], 1)
        self.assertEqual(broken(lambda a: a["qa-tester"].update(peer_reviewer="ghost"))[0], 1)
        self.assertEqual(broken(lambda a: a["qa-tester"].update(peer_reviewer="qa-lead"))[0], 1)  # equals reviewer
        self.assertEqual(broken(lambda a: a["qa-tester"].update(skills=["no-such-skill"]))[0], 1) if os.path.isdir(os.path.join(self.root, ".claude", "skills")) else None
        def cyc(a):
            a["producer"].update(reports_to=["qa-tester"], tier=3); a["qa-tester"].update(reports_to=["producer"])
        self.assertEqual(broken(cyc)[0], 1)

    def test_inferred_agent_gets_gap_and_workspace(self):
        wf(os.path.join(self.root, ".claude", "agents", "new-guy.md"), "---\nname: new-guy\ndescription: x\n---\n")
        self.assertEqual(self.t("workspaces")[0], 0)
        self.assertTrue(os.path.isfile(os.path.join(self.root, "production", "team", "new-guy", "README.md")))
        self.assertIn("new-guy", self.t("gap", "list")[1] + "".join(os.listdir(os.path.join(self.root, "production", "gaps"))))
        self.t("workspaces")  # rerun: no duplicate gap
        self.assertEqual(len([n for n in os.listdir(os.path.join(self.root, "production", "gaps")) if n.startswith("GAP-")]), 1)


class InitTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="init test ")
        self.root = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def init(self, *a):
        return py(INIT, "--target", self.root, *a)

    def snapshot(self):
        res = {}
        for r, _, fs in os.walk(self.root):
            for f in fs:
                p = os.path.join(r, f)
                with open(p, "rb") as fh:
                    res[os.path.relpath(p, self.root)] = fh.read()
        return res

    def test_empty_project_then_idempotent(self):
        rc, out, err = self.init()
        self.assertEqual(rc, 0, err)
        for p in ("tools/locks.py", "tools/team.py", ".claude/skills/day-start/SKILL.md", "production/team/hierarchy.json", "production/journal/_INDEX.md",
                  ".claude/hooks/lock-guard.sh", "CLAUDE.md", ".gitignore", ".claude/settings.json"):
            self.assertTrue(os.path.isfile(os.path.join(self.root, p)), p)
        # Unreal_v2 hierarchy ships UE specialists; Godot agents must not be invented.
        team_dirs = os.listdir(os.path.join(self.root, "production", "team"))
        self.assertGreaterEqual(team_dirs.count("ue-gas-specialist"), 1)
        self.assertEqual(sum(1 for n in team_dirs if n.startswith("godot-")), 0)
        s = json.loads(rf(os.path.join(self.root, ".claude", "settings.json")))
        self.assertEqual(len(s["hooks"]["PreToolUse"]), 2)
        before = self.snapshot()
        rc, out, _ = self.init("--patch-agents")
        self.assertEqual(rc, 0)
        again = self.snapshot()
        self.assertEqual(before, again)
        rc, out, _ = self.init()
        self.assertEqual(self.snapshot(), again)

    def test_existing_partial_structure_and_no_overwrite(self):
        wf(os.path.join(self.root, ".claude", "agents", "producer.md"), "---\nname: producer\ndescription: p\n---\nBody\r\n")
        wf(os.path.join(self.root, "production", "team", "producer", "README.md"), "MY OWN README\n")
        wf(os.path.join(self.root, "production", "journal", "2026-01-01.md"), "# mine\n")
        wf(os.path.join(self.root, "tools", "locks.py"), "# my own locks\n")
        wf(os.path.join(self.root, "CLAUDE.md"), "# Project\r\nline\r\n")
        wf(os.path.join(self.root, ".gitignore"), "bin/\r\n")
        wf(os.path.join(self.root, ".claude", "settings.json"), json.dumps({"hooks": {"SessionStart": [{"matcher": "", "hooks": [{"type": "command", "command": "echo hi"}]}]}, "model": "x"}))
        self.assertEqual(self.init("--patch-agents")[0], 0)
        self.assertEqual(rf(os.path.join(self.root, "production", "team", "producer", "README.md")), "MY OWN README\n")
        self.assertEqual(rf(os.path.join(self.root, "production", "journal", "2026-01-01.md")), "# mine\n")
        self.assertEqual(rf(os.path.join(self.root, "tools", "locks.py")), "# my own locks\n")
        claude = rf(os.path.join(self.root, "CLAUDE.md"))
        self.assertTrue(claude.startswith("# Project\r\nline\r\n"))
        self.assertNotIn("\r\n\n", claude.replace("\r\n", "\r\n"))  # consistent CRLF
        self.assertTrue(rf(os.path.join(self.root, ".claude", "agents", "producer.md")).startswith("---\nname: producer"))
        s = json.loads(rf(os.path.join(self.root, ".claude", "settings.json")))
        self.assertEqual(s["model"], "x")
        cmds = [h["command"] for g in s["hooks"]["SessionStart"] for h in g["hooks"]]
        self.assertIn("echo hi", cmds)
        self.assertTrue(any("team-start.sh" in c for c in cmds))
        self.assertTrue(os.path.exists(os.path.join(self.root, ".claude", "settings.json.bak-team-init")))

    def test_invalid_settings_json_is_left_alone(self):
        wf(os.path.join(self.root, ".claude", "settings.json"), "{ not json")
        rc, out, _ = self.init()
        self.assertEqual(rc, 0)
        self.assertIn("SKIPPED", out)
        self.assertEqual(rf(os.path.join(self.root, ".claude", "settings.json")), "{ not json")

    def test_settings_with_bom(self):
        os.makedirs(os.path.join(self.root, ".claude"))
        with open(os.path.join(self.root, ".claude", "settings.json"), "wb") as f:
            f.write(b"\xef\xbb\xbf" + json.dumps({"permissions": {"allow": []}}).encode())
        self.assertEqual(self.init()[0], 0)
        self.assertTrue(any("lock-guard" in json.dumps(g) for g in json.loads(rf(os.path.join(self.root, ".claude", "settings.json")).lstrip("\ufeff"))["hooks"]["PreToolUse"]))

    def test_dry_run_changes_nothing(self):
        self.assertEqual(self.init("--dry-run", "--patch-agents")[0], 0)
        self.assertEqual(self.snapshot(), {})

    def test_missing_target(self):
        self.assertEqual(py(INIT, "--target", os.path.join(self.root, "nope"))[0], 2)

    def test_new_agent_gets_workspace_on_rerun(self):
        self.init()
        wf(os.path.join(self.root, ".claude", "agents", "late-agent.md"), "---\nname: late-agent\ndescription: x\n---\n")
        self.init()
        self.assertTrue(os.path.isdir(os.path.join(self.root, "production", "team", "late-agent", "inbox")))

    def test_legacy_hook_commands_upgraded_and_no_duplicates(self):
        os.makedirs(os.path.join(self.root, ".claude"))
        legacy = {"hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": 'bash "$CLAUDE_PROJECT_DIR/.claude/hooks/team-start.sh"'}]}],
                            "PreToolUse": [{"matcher": "Write|Edit|MultiEdit", "hooks": [{"type": "command", "command": 'bash "$CLAUDE_PROJECT_DIR/.claude/hooks/lock-guard.sh"'}]}]}}
        wf(os.path.join(self.root, ".claude", "settings.json"), json.dumps(legacy))
        rc, out, err = self.init()
        self.assertEqual(rc, 0, err)
        txt = rf(os.path.join(self.root, ".claude", "settings.json"))
        self.assertNotIn('"$CLAUDE_PROJECT_DIR/.claude/hooks', txt)         # empty-var bug (anthropics/claude-code#33815): must fall back to cwd
        s = json.loads(txt)
        cmds = [h["command"] for g in s["hooks"]["PreToolUse"] for h in g["hooks"]]
        self.assertEqual(len(cmds), len(set(cmds)))
        self.assertEqual(len(s["hooks"]["SessionStart"]), 1)



@unittest.skipUnless(BASH, "bash not available")
class HookTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="hook test ")
        self.root = self.tmp.name
        make_project(self.root)
        for f in ("tools/locks.py", "tools/team.py", "tools/boundaries.py", "tools/memory_levels.py", "tools/governance.py", ".claude/hooks/lock-guard.sh", ".claude/hooks/team-start.sh"):
            os.makedirs(os.path.dirname(os.path.join(self.root, f)), exist_ok=True)
            shutil.copy(os.path.join(KIT, f), os.path.join(self.root, f))

    def tearDown(self):
        self.tmp.cleanup()

    def hook(self, name, stdin, *args, env=None, cwd=None):
        e = dict(os.environ)
        e["CLAUDE_PROJECT_DIR"] = self.root
        e.pop("CCGS_LOCK_MODE", None)
        e.update(env or {})
        p = subprocess.run([BASH, os.path.join(self.root, ".claude", "hooks", name)] + list(args), input=stdin, capture_output=True, env=e, cwd=cwd)
        return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")

    def test_hook_works_with_empty_project_dir_var(self):
        e = {"CLAUDE_PROJECT_DIR": ""}
        p = subprocess.run([BASH, "-c", 'bash "${CLAUDE_PROJECT_DIR:-.}/.claude/hooks/lock-guard.sh"'], input=b"{}", capture_output=True, cwd=self.root,
                           env={**os.environ, **e})
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertTrue(os.path.exists(os.path.join(self.root, "production", "locks", ".guard-heartbeat")))
        rc, out, _ = py(os.path.join(self.root, "tools", "team.py"), "--root", self.root, "status")
        self.assertIn("Lock-guard hook last ran:", out); self.assertNotIn("never", out.split("Lock-guard hook last ran:")[1].split("\n")[0])

    def test_guard_bad_and_empty_stdin(self):
        for stdin in (b"", b"garbage", b"{}", b"[1]", b'{"tool_input":{"file_path":""}}'):
            self.assertEqual(self.hook("lock-guard.sh", stdin)[0], 0, stdin)

    def test_guard_blocks_foreign_lock_with_spaces_in_path(self):
        py(os.path.join(self.root, "tools", "locks.py"), "--root", self.root, "acquire", "Source/A B.cpp", "--owner", "x", "--task", "T")
        ev = json.dumps({"tool_input": {"file_path": os.path.join(self.root, "Source", "A B.cpp")}, "agent_type": "y"}).encode()
        self.assertEqual(self.hook("lock-guard.sh", ev)[0], 2)

    def test_guard_bash_mode_via_hook(self):
        ev = lambda c: json.dumps({"tool_input": {"command": c}}).encode()
        self.assertEqual(self.hook("lock-guard.sh", ev("find . -delete"), "guard-bash")[0], 2)
        self.assertEqual(self.hook("lock-guard.sh", ev("git branch -d x"), "guard-bash")[0], 0)

    def test_without_project_dir_env_uses_cwd(self):
        py(os.path.join(self.root, "tools", "locks.py"), "--root", self.root, "acquire", "Source/C.cpp", "--owner", "x", "--task", "T")
        ev = json.dumps({"tool_input": {"file_path": os.path.join(self.root, "Source", "C.cpp")}, "agent_type": "y"}).encode()
        e = dict(os.environ); e.pop("CLAUDE_PROJECT_DIR", None)
        p = subprocess.run([BASH, os.path.join(self.root, ".claude", "hooks", "lock-guard.sh")], input=ev, capture_output=True, env=e, cwd=self.root)
        self.assertEqual(p.returncode, 2)

    def test_no_python_is_fail_open(self):
        if os.name == "nt":
            self.skipTest("cannot hide python on Windows PATH reliably")
        rc, out, _ = self.hook("lock-guard.sh", b"{}", env={"PATH": "/nonexistent"})
        self.assertEqual(rc, 0)

    def test_team_start_banner_and_no_stdin_read(self):
        rc, out, _ = self.hook("team-start.sh", None)
        self.assertEqual(rc, 0)
        self.assertIn("/day-start", out)
        self.assertTrue(os.path.isfile(os.path.join(self.root, "production", "memory", "previous-day.md")))

    def test_team_start_without_tools_is_silent(self):
        os.remove(os.path.join(self.root, "tools", "team.py"))
        self.assertEqual(self.hook("team-start.sh", None)[0], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
