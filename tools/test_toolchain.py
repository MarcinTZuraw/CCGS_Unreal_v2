#!/usr/bin/env python3
"""Tests for tools/toolchain.py (and the `tools` field checked by team.py validate). Temp sandboxes only.
Usage: python tools/test_toolchain.py"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
TC = os.path.join(HERE, "toolchain.py")
TEAM = os.path.join(HERE, "team.py")
AGENTS = ["producer", "creative-director", "technical-director", "art-director", "technical-artist", "sound-designer"]


def run(script, *args, env=None, cwd=None):
    e = dict(os.environ)
    e.pop("CCGS_AGENT", None)
    e.update(env or {})
    p = subprocess.run([sys.executable, script] + list(args), capture_output=True, env=e, cwd=cwd)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def make_project(root):
    for a in AGENTS:
        os.makedirs(os.path.join(root, ".claude", "agents"), exist_ok=True)
        with open(os.path.join(root, ".claude", "agents", a + ".md"), "w", encoding="utf-8") as f:
            f.write("---\nname: %s\ndescription: \"t\"\n---\nx\n" % a)
    for d in ("gaps", "handoffs", "reviews"):
        os.makedirs(os.path.join(root, "production", d), exist_ok=True)
    os.makedirs(os.path.join(root, "production", "team"), exist_ok=True)
    shutil.copy(os.path.join(KIT, "production", "team", "hierarchy.json"), os.path.join(root, "production", "team", "hierarchy.json"))
    sys.path.insert(0, HERE)
    import toolchain
    with open(os.path.join(root, "production", "toolchain.json"), "w", encoding="utf-8") as f:
        json.dump(toolchain.template_data(), f)
    for a in AGENTS:
        for s in ("inbox", "outbox"):
            os.makedirs(os.path.join(root, "production", "team", a, s), exist_ok=True)


class Base(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="tc-test-")
        make_project(self.root)
        self.fp = os.path.join(self.root, "production", "toolchain.json")

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def tc(self, *args, **kw):
        return run(TC, "--root", self.root, *args, **kw)

    def data(self):
        with open(self.fp, encoding="utf-8") as f:
            return json.load(f)

    def entry(self, i):
        return next(e for e in self.data()["entries"] if e["id"] == i)

    def setup_ready(self, cat="modeling", prog="Blender", agents="technical-artist"):
        self.assertEqual(self.tc("assign", "--category", cat, "--program", prog, "--license", "free", "--agents", agents)[0], 0)
        self.assertEqual(self.tc("login-confirm", "--category", cat)[0], 0)


class TestRequire(Base):
    def test_unassigned_exit3_polish(self):
        rc, out, _ = self.tc("require", "--agent", "technical-artist", "--category", "modeling")
        self.assertEqual(rc, 3)
        self.assertIn("BRAK PODPIĘCIA", out)
        self.assertIn("producent", out)
        self.assertIn("NIE podejmuj pracy", out)

    def test_assigned_but_login_missing_exit3(self):
        self.tc("assign", "--category", "modeling", "--program", "Blender", "--license", "free", "--agents", "technical-artist")
        rc, out, _ = self.tc("require", "--agent", "technical-artist", "--category", "modeling")
        self.assertEqual(rc, 3)
        self.assertIn("login-confirm", out)
        self.assertIn("zaloguj", out)

    def test_login_required_exit3(self):
        self.setup_ready()
        self.tc("login-reset", "--category", "modeling")
        self.assertEqual(self.entry("modeling")["status"], "login-required")
        self.assertEqual(self.tc("require", "--agent", "technical-artist", "--category", "modeling")[0], 3)

    def test_ready_exit0(self):
        self.setup_ready()
        rc, out, _ = self.tc("require", "--agent", "technical-artist", "--category", "modeling")
        self.assertEqual(rc, 0, out)
        self.assertIn("OK", out)

    def test_ready_other_agent_exit3_not_owner(self):
        self.setup_ready()
        rc, out, _ = self.tc("require", "--agent", "sound-designer", "--category", "modeling")
        self.assertEqual(rc, 3)
        self.assertIn("owner_agents", out)
        self.assertEqual(self.tc("assign", "--id", "modeling", "--add", "sound-designer")[0], 0)
        self.assertEqual(self.entry("modeling")["status"], "ready")  # adding an agent keeps the login
        self.assertEqual(self.tc("require", "--agent", "sound-designer", "--category", "modeling")[0], 0)

    def test_wildcard_agents(self):
        self.setup_ready(agents="*")
        self.assertEqual(self.tc("require", "--agent", "art-director", "--category", "modeling")[0], 0)

    def test_declined_exit3(self):
        self.tc("decline", "--category", "music", "--reason", "muzyka z zewnątrz")
        rc, out, _ = self.tc("require", "--agent", "sound-designer", "--category", "music")
        self.assertEqual(rc, 3)
        self.assertIn("odrzucił", out)
        self.assertEqual(self.entry("music")["notes"], "muzyka z zewnątrz")

    def test_missing_file_exit3(self):
        os.remove(self.fp)
        rc, out, _ = self.tc("require", "--agent", "technical-artist", "--category", "modeling")
        self.assertEqual(rc, 3)
        self.assertIn("init", out)

    def test_paid_is_only_a_reminder(self):
        rc, out, _ = self.tc("assign", "--category", "texturing", "--program", "Substance Painter", "--license", "subscription", "--agents", "technical-artist")
        self.assertEqual(rc, 0)
        self.assertIn("Przypomnienie", out)
        self.tc("login-confirm", "--category", "texturing")
        rc, out, _ = self.tc("require", "--agent", "technical-artist", "--category", "texturing")
        self.assertEqual(rc, 0)
        self.assertIn("Przypomnienie", out)

    def test_status_ready_but_login_false_is_not_ready(self):
        self.setup_ready()
        d = self.data()
        for e in d["entries"]:
            if e["id"] == "modeling":
                e["login_confirmed"] = False
        with open(self.fp, "w", encoding="utf-8") as f:
            json.dump(d, f)
        self.assertEqual(self.tc("require", "--agent", "technical-artist", "--category", "modeling")[0], 3)
        self.assertEqual(self.tc("validate")[0], 1)

    def test_notify_creates_gap_and_inbox_once(self):
        rc, out, _ = self.tc("require", "--agent", "technical-artist", "--category", "vfx", "--notify")
        self.assertEqual(rc, 3)
        self.assertIn("GAP-001", out)
        gaps = [f for f in os.listdir(os.path.join(self.root, "production", "gaps")) if f.startswith("GAP-")]
        self.assertEqual(len(gaps), 1)
        inbox = os.listdir(os.path.join(self.root, "production", "team", "producer", "inbox"))
        self.assertTrue(any(f.endswith(".md") for f in inbox))
        self.tc("require", "--agent", "technical-artist", "--category", "vfx", "--notify")
        gaps = [f for f in os.listdir(os.path.join(self.root, "production", "gaps")) if f.startswith("GAP-")]
        self.assertEqual(len(gaps), 1, "no duplicate gap")

    def test_bad_category_and_agent_exit2(self):
        self.assertEqual(self.tc("require", "--agent", "technical-artist", "--category", "nonsense")[0], 2)
        self.assertEqual(self.tc("require", "--agent", "Bad Agent", "--category", "modeling")[0], 2)


class TestAgentNamesAndRoles(Base):
    def test_invalid_agent_names_rejected(self):
        for bad in ("../x", "Art", "-a", "a b", "a" * 65):
            rc, _, err = self.tc("assign", "--category", "audio", "--program", "Audacity", "--agents", bad)
            self.assertEqual(rc, 2, bad)
        self.assertEqual(self.entry("audio")["status"], "unassigned")

    def test_valid_name_64_chars(self):
        n = "a" + "b" * 63
        self.assertEqual(self.tc("assign", "--category", "audio", "--program", "Audacity", "--agents", n)[0], 0)

    def test_only_producer_may_assign_or_confirm(self):
        rc, _, err = self.tc("assign", "--category", "audio", "--program", "Audacity", "--agents", "sound-designer", env={"CCGS_AGENT": "sound-designer"})
        self.assertEqual(rc, 2)
        self.assertIn("producent", err)
        self.assertEqual(self.tc("assign", "--category", "audio", "--program", "Audacity", "--agents", "sound-designer", env={"CCGS_AGENT": "producer"})[0], 0)
        self.assertEqual(self.tc("login-confirm", "--category", "audio", env={"CCGS_AGENT": "sound-designer"})[0], 2)
        self.assertEqual(self.entry("audio")["login_confirmed"], False)
        self.assertEqual(self.tc("login-confirm", "--category", "audio", env={"CCGS_AGENT": "producer"})[0], 0)

    def test_login_confirm_needs_assignment(self):
        self.assertEqual(self.tc("login-confirm", "--category", "audio")[0], 2)


class TestValidate(Base):
    def test_template_valid(self):
        rc, out, _ = self.tc("validate")
        self.assertEqual(rc, 0, out)
        self.assertEqual(len(self.data()["entries"]), 11)
        self.assertTrue(all(e["status"] == "unassigned" and e["login_confirmed"] is False for e in self.data()["entries"]))

    def test_shipped_registry_is_the_template_plus_blender(self):
        sys.path.insert(0, HERE)
        import install_blender_mcp
        import toolchain
        with open(os.path.join(KIT, "production", "toolchain.json"), encoding="utf-8") as f:
            shipped = json.load(f)
        template = toolchain.template_data()
        self.assertEqual((shipped["version"], shipped["spec"], shipped["note"]),
                         (template["version"], template["spec"], template["note"]))
        self.assertEqual([e["id"] for e in shipped["entries"]], [e["id"] for e in template["entries"]])
        for got, want in zip(shipped["entries"], template["entries"]):
            if got["id"] in ("modeling", "concept-art"):
                continue
            if got["status"] == "unassigned":
                self.assertEqual(got, want)
                continue
            # B5 (audit 2026-11-27): a program verified on disk may be assigned, never pre-confirmed;
            # the login stays the producer's step and the launcher path carries no drive letter.
            self.assertEqual(got["status"], "assigned", got["id"])
            self.assertIs(got["login_confirmed"], False, got["id"])
            self.assertTrue(got["program"] and got["owner_agents"], got["id"])
            self.assertNotRegex(got["path_or_launcher"], r"(?i)\b[a-z]:[\\/]", got["id"])
        self.assertEqual(install_blender_mcp.check(), [])

    def _mut(self, fn):
        d = self.data()
        fn(d)
        with open(self.fp, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False)

    def test_detects_errors(self):
        sys.path.insert(0, HERE)
        import toolchain
        cases = {
            "bad category": lambda d: d["entries"][0].__setitem__("category", "zzz"),
            "bad license": lambda d: d["entries"][0].__setitem__("license", "gratis"),
            "bad status": lambda d: d["entries"][0].__setitem__("status", "done"),
            "login not bool": lambda d: d["entries"][0].__setitem__("login_confirmed", "yes"),
            "bad id": lambda d: d["entries"][0].__setitem__("id", "Bad Id"),
            "dup id": lambda d: d["entries"][1].__setitem__("id", d["entries"][0]["id"]),
            "bad agent": lambda d: d["entries"][0].__setitem__("owner_agents", ["Bad_Name"]),
            "ready without login": lambda d: d["entries"][0].update(status="ready", program="X", owner_agents=["a"]),
            "assigned without program": lambda d: d["entries"][0].update(status="assigned"),
            "password field": lambda d: d["entries"][0].__setitem__("password", "hunter2"),
            "missing field": lambda d: d["entries"][0].pop("notes"),
            "bad date": lambda d: d["entries"][0].__setitem__("last_checked", "yesterday"),
            "bad version": lambda d: d.__setitem__("version", 7),
        }
        for name, fn in cases.items():
            with open(self.fp, "w", encoding="utf-8") as f:
                json.dump(toolchain.template_data(), f)
            self._mut(fn)
            rc, out, _ = self.tc("validate")
            self.assertEqual(rc, 1, "%s -> %s" % (name, out))

    def test_invalid_json_exit1(self):
        with open(self.fp, "w", encoding="utf-8") as f:
            f.write("{nope")
        self.assertEqual(self.tc("validate")[0], 1)

    def test_bom_tolerated(self):
        with open(self.fp, "rb") as f:
            raw = f.read()
        with open(self.fp, "wb") as f:
            f.write(b"\xef\xbb\xbf" + raw)
        self.assertEqual(self.tc("validate")[0], 0)

    def test_team_validate_checks_tools_field(self):
        hp = os.path.join(self.root, "production", "team", "hierarchy.json")
        with open(hp, encoding="utf-8") as f:
            h = json.load(f)
        h["agents"]["art-director"]["tools"] = ["modeling", "texturing"]
        with open(hp, "w", encoding="utf-8") as f:
            json.dump(h, f)
        rc, out, _ = run(TEAM, "--root", self.root, "validate")
        self.assertNotIn("tools must be", out)
        h["agents"]["art-director"]["tools"] = ["modeling", "bogus"]
        with open(hp, "w", encoding="utf-8") as f:
            json.dump(h, f)
        rc, out, _ = run(TEAM, "--root", self.root, "validate")
        self.assertEqual(rc, 1)
        self.assertIn("bogus", out)
        h["agents"]["art-director"]["tools"] = "modeling"
        with open(hp, "w", encoding="utf-8") as f:
            json.dump(h, f)
        self.assertEqual(run(TEAM, "--root", self.root, "validate")[0], 1)

    def test_hierarchy_without_tools_still_valid(self):
        hp = os.path.join(self.root, "production", "team", "hierarchy.json")
        with open(hp, encoding="utf-8") as f:
            h = json.load(f)
        for v in h["agents"].values():
            v.pop("tools", None)
        with open(hp, "w", encoding="utf-8") as f:
            json.dump(h, f)
        rc, out, _ = run(TEAM, "--root", self.root, "validate")
        self.assertEqual(rc, 0, out)

    def test_real_hierarchy_tools_are_valid_categories(self):
        sys.path.insert(0, HERE)
        import toolchain
        with open(os.path.join(KIT, "production", "team", "hierarchy.json"), encoding="utf-8") as f:
            h = json.load(f)
        withtools = {n: v["tools"] for n, v in h["agents"].items() if "tools" in v}
        self.assertTrue(withtools)
        for n, t in withtools.items():
            self.assertTrue(set(t) <= set(toolchain.CATEGORIES), n)


class TestParallelAndUtf8(Base):
    def test_parallel_assign_keeps_every_write(self):
        cats = ["modeling", "texturing", "animation", "audio", "music", "vfx", "ui-art", "concept-art", "video", "version-control", "other"]

        def go(c):
            return self.tc("assign", "--category", c, "--program", "Prog" + c, "--license", "free", "--agents", "technical-artist")[0]
        with ThreadPoolExecutor(max_workers=11) as ex:
            rcs = list(ex.map(go, cats))
        self.assertEqual(rcs, [0] * 11)
        d = self.data()
        self.assertEqual(len(d["entries"]), 11)
        self.assertTrue(all(e["status"] == "assigned" for e in d["entries"]))
        self.assertEqual(self.tc("validate")[0], 0)
        self.assertFalse([f for f in os.listdir(os.path.join(self.root, "production")) if f.endswith((".tmp", ".lck"))])

    def test_parallel_same_category_new_entries_have_unique_ids(self):
        def go(i):
            return self.tc("assign", "--category", "audio", "--program", "Tool %d" % i, "--agents", "sound-designer")[0]
        with ThreadPoolExecutor(max_workers=8) as ex:
            rcs = list(ex.map(go, range(8)))
        self.assertEqual(rcs, [0] * 8)
        ids = [e["id"] for e in self.data()["entries"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len([e for e in self.data()["entries"] if e["category"] == "audio"]), 8)
        self.assertEqual(self.tc("validate")[0], 0)

    def test_parallel_readers_during_writes_never_see_broken_json(self):
        def writer(i):
            return self.tc("assign", "--category", "vfx", "--program", "V%d" % i, "--agents", "technical-artist")[0]

        def reader(_):
            return self.tc("require", "--agent", "technical-artist", "--category", "vfx", "--quiet")[0]
        with ThreadPoolExecutor(max_workers=10) as ex:
            ws = [ex.submit(writer, i) for i in range(5)]
            rs = [ex.submit(reader, i) for i in range(10)]
            self.assertEqual([w.result() for w in ws], [0] * 5)
            self.assertTrue(all(r.result() in (0, 3) for r in rs))

    def test_utf8_roundtrip(self):
        rc, _, _ = self.tc("assign", "--category", "music", "--program", "FL Studio", "--license", "paid", "--agents", "sound-designer",
                           "--notes", "Zażółć gęślą jaźń - ścieżka dźwiękowa", "--path", "C:\\Programy\\Łódź\\FL.exe")
        self.assertEqual(rc, 0)
        with open(self.fp, "rb") as f:
            raw = f.read()
        self.assertIn("Zażółć gęślą jaźń".encode("utf-8"), raw)  # not \u escaped, not cp1250
        self.assertFalse(raw.startswith(b"\xef\xbb\xbf"))
        self.assertNotIn(b"\r\n", raw)
        self.assertEqual(self.entry("music")["notes"], "Zażółć gęślą jaźń - ścieżka dźwiękowa")
        rc, out, _ = self.tc("list", "--category", "music")
        self.assertIn("FL Studio", out)


class TestReportAndBrief(Base):
    def test_brief_silent_when_nothing_missing(self):
        for c in ("modeling", "texturing", "animation", "audio", "music", "vfx", "ui-art", "concept-art", "video", "version-control"):
            self.setup_ready(cat=c, prog="P-" + c, agents="*")
        self.tc("decline", "--category", "other")
        rc, out, _ = self.tc("brief")
        self.assertEqual((rc, out.strip()), (0, ""))

    def test_brief_counts(self):
        rc, out, _ = self.tc("brief")
        self.assertEqual(rc, 0)
        self.assertIn("niepodpięte kategorie: 11", out)
        self.setup_ready()
        self.assertIn("niepodpięte kategorie: 10", self.tc("brief")[1])

    def test_report_lists_missing_and_strict_exit(self):
        rc, out, _ = self.tc("report")
        self.assertEqual(rc, 0)
        self.assertIn("Niepodpięte kategorie (11)", out)
        self.assertEqual(self.tc("report", "--strict")[0], 3)
        j = json.loads(self.tc("report", "--json")[1])
        self.assertEqual(len(j["unassigned_categories"]), 11)
        self.assertIn("technical-artist", j["blocked_agents"])  # hierarchy.json 'tools'

    def test_team_status_mentions_toolchain(self):
        rc, out, _ = run(TEAM, "--root", self.root, "status")
        self.assertIn("Podpięcia programów", out)

    def test_hook_prints_line_and_is_silent_without_registry(self):
        bash = shutil.which("bash")
        if os.name == "nt" and os.path.isfile(r"C:\Program Files\Git\bin\bash.exe"):
            bash = r"C:\Program Files\Git\bin\bash.exe"
        if not bash:
            self.skipTest("bash not available")
        os.makedirs(os.path.join(self.root, "tools"), exist_ok=True)
        for f in ("locks.py", "team.py", "boundaries.py", "memory_levels.py", "governance.py", "toolchain.py"):
            shutil.copy(os.path.join(HERE, f), os.path.join(self.root, "tools", f))
        hook = os.path.join(KIT, ".claude", "hooks", "team-start.sh")
        env = dict(os.environ, CLAUDE_PROJECT_DIR=self.root)
        p = subprocess.run([bash, hook], capture_output=True, env=env)
        self.assertIn("Podpięcia programów".encode("utf-8"), p.stdout)
        os.remove(self.fp)
        p = subprocess.run([bash, hook], capture_output=True, env=env)
        self.assertNotIn("Podpięcia".encode("utf-8"), p.stdout)


class TestReviewFixes(Base):
    """v1.3.0 draft: defects found in the line-by-line review of toolchain.py."""

    def write_raw(self, b):
        with open(self.fp, "wb") as f:
            f.write(b)

    def test_validate_unhashable_id_is_an_error_not_a_crash(self):
        d = self.data(); d["entries"][0]["id"] = ["x"]
        self.write_raw(json.dumps(d).encode())
        rc, out, err = self.tc("validate")
        self.assertEqual(rc, 1); self.assertNotIn("Traceback", err); self.assertIn("niepoprawne", out)

    def test_login_reset_by_category_picks_the_hooked_entry(self):
        self.setup_ready()
        d = self.data()
        d["entries"].append({"id": "modeling-extra", "category": "modeling", "program": "", "license": "unknown", "status": "unassigned",
                             "login_confirmed": False, "owner_agents": [], "path_or_launcher": "", "notes": "", "last_checked": ""})
        self.write_raw(json.dumps(d).encode())
        rc, out, err = self.tc("login-reset", "--category", "modeling")
        self.assertEqual(rc, 0, err)
        self.assertEqual(self.entry("modeling")["status"], "login-required")
        self.assertEqual(self.tc("login-confirm", "--category", "modeling")[0], 0)   # confirm picks it back, not the empty slot
        self.assertEqual(self.entry("modeling")["status"], "ready")

    def test_corrupt_registry_is_reported_not_called_missing(self):
        self.write_raw(b"{not json")
        rc, out, _ = self.tc("status")
        self.assertEqual(rc, 2); self.assertIn("USZKODZONY", out)
        rc, out, _ = self.tc("report", "--strict")
        self.assertEqual(rc, 3); self.assertIn("USZKODZONY", out)
        self.assertIn("USZKODZONY", self.tc("brief")[1])
        self.assertEqual(json.loads(self.tc("report", "--json")[1])["file_present"], True)

    def test_non_utf8_registry_is_refused_and_never_rewritten(self):
        raw = self.data()
        raw["entries"][0]["notes"] = "PLACEHOLDER"
        b = json.dumps(raw).encode().replace(b"PLACEHOLDER", b"\xff\xfe")
        self.write_raw(b)
        self.assertEqual(self.tc("require", "--agent", "technical-artist", "--category", "modeling")[0], 2)
        self.assertEqual(self.tc("assign", "--category", "audio", "--program", "Reaper", "--agents", "sound-designer")[0], 2)
        with open(self.fp, "rb") as f:
            self.assertEqual(f.read(), b)

    def test_list_skips_non_object_entries_and_save_leaves_no_temp_files(self):
        d = self.data(); d["entries"].append("junk")
        self.write_raw(json.dumps(d).encode())
        rc, _, err = self.tc("list")
        self.assertEqual(rc, 0); self.assertNotIn("Traceback", err)
        d["entries"].pop()
        self.write_raw(json.dumps(d).encode())
        self.setup_ready()
        self.assertEqual([f for f in os.listdir(os.path.dirname(self.fp)) if f.endswith(".tmp")], [])


if __name__ == "__main__":
    unittest.main(verbosity=1)
