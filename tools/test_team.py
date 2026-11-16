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
import time
import unittest
import unittest.mock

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


def cleanup_tmp(tmp, tries=10):
    """TemporaryDirectory.cleanup() with retries: on Windows a just-run child process / AV scanner / indexer can briefly
    hold a freshly written file (WinError 5/32), which made the suite flaky under load. Real leaks still surface at the end."""
    for i in range(tries):
        try:
            tmp.cleanup()
            return
        except OSError:
            if i == tries - 1:
                raise
            time.sleep(0.2 * (i + 1))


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


def card_args(root, **over):
    os.makedirs(os.path.join(root, "design", "gdd"), exist_ok=True)
    with open(os.path.join(root, "design", "gdd", "hero.md"), "w", encoding="utf-8") as f:
        f.write("# Hero\n")
    c = {"--goal": "Ship the hero jump.", "--inputs": "design/gdd/hero.md", "--outputs": "Source/Game/Hero.cpp",
         "--done-when": "`python tools/step.py verify T-1` exits 0", "--out-of-scope": "no new mechanics, nothing outside design/gdd/hero.md",
         "--hand-to": "qa-lead", "--budget": "2"}
    c.update(over)
    return [x for kv in c.items() if kv[1] is not None for x in kv]


class TeamTests(unittest.TestCase):
    def card(self, **over):
        return card_args(self.root, **over)

    def setUp(self):
        # isolation: ambient agent/project vars must not leak into child processes (Popen inherits os.environ)
        patcher = unittest.mock.patch.dict(os.environ)
        patcher.start()
        self.addCleanup(patcher.stop)
        for v in ("CCGS_AGENT", "CLAUDE_PROJECT_DIR"):
            os.environ.pop(v, None)
        self.tmp = tempfile.TemporaryDirectory(prefix="team test ")  # space in path on purpose
        self.root = self.tmp.name
        make_project(self.root)
        self.t = lambda *a, **k: py(TEAM, "--root", self.root, *a, **k)
        self.assertEqual(self.t("workspaces")[0], 0)

    def tearDown(self):
        cleanup_tmp(self.tmp)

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
        self.assertEqual(self.t("handoff", "new", "--from", "producer", "--to", "qa-lead", "--slug", "zażółć", "--task", "T-ł", *self.card(**{"--goal": "Zażółć gęślą jaźń", "--hand-to": "producer"}))[0], 0)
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
            self.assertEqual(self.t("handoff", "new", "--from", "producer", "--to", "qa-lead", "--slug", "same", *self.card(**{"--hand-to": "producer"}))[0], 0)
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


class JournalAndValidationTests(unittest.TestCase):
    """v1.2.1: journal rejects unknown agents; handoff/review enforce complete sections and who may approve."""

    def setUp(self):
        patcher = unittest.mock.patch.dict(os.environ)
        patcher.start()
        self.addCleanup(patcher.stop)
        for v in ("CCGS_AGENT", "CLAUDE_PROJECT_DIR"):
            os.environ.pop(v, None)
        self.tmp = tempfile.TemporaryDirectory(prefix="val test ")
        self.root = self.tmp.name
        make_project(self.root)
        self.t = lambda *a, **k: py(TEAM, "--root", self.root, *a, **k)
        self.assertEqual(self.t("workspaces")[0], 0)
        self.addCleanup(cleanup_tmp, self.tmp)

    def dir(self, sub):
        return os.path.join(self.root, "production", sub)

    def doc(self, sub, prefix):
        names = [n for n in os.listdir(self.dir(sub)) if n.startswith(prefix)]
        self.assertEqual(len(names), 1, names)
        return os.path.join(self.dir(sub), names[0]), names[0][:-3]

    def card(self, **over):
        return card_args(self.root, **over)

    def fill(self, fp, **sections):
        text = rf(fp)
        for title, body in sections.items():
            title = title.replace("_", " ")
            head = "## %s\n" % title
            i = text.index(head) + len(head)
            j = text.find("\n## ", i)
            j = len(text) if j < 0 else j + 1
            text = text[:i] + body + "\n\n" + text[j:]
        wf(fp, text)

    # ---- (5) journal
    def test_journal_unknown_agent_exit_2_and_nothing_written(self):
        rc, out, err = self.t("journal", "nobody", "x", "--kind", "done", "--date", "2026-03-02")
        self.assertEqual(rc, 2); self.assertIn("unknown agent", err)
        self.assertFalse(os.path.exists(os.path.join(self.dir("journal"), "2026-03-02.md")))
        self.assertEqual(self.t("journal", "NoBody", "x")[0], 2)                      # bad name still 2
        self.assertEqual(self.t("journal", "qa-lead", "ok", "--date", "2026-03-02")[0], 0)
        self.assertEqual(self.t("journal", "user", "from the human", "--date", "2026-03-02")[0], 0)
        self.assertEqual(self.t("journal", "qa-lead", "x", "--kind", "bogus")[0], 2)
        self.assertNotIn("nobody", rf(os.path.join(self.dir("journal"), "2026-03-02.md")))

    # ---- (4) handoff
    def new_handoff(self, frm="lead-programmer", to="gameplay-programmer"):
        rc, _, err = self.t("handoff", "new", "--from", frm, "--to", to, "--slug", "job", "--task", "T-1", *self.card())
        self.assertEqual(rc, 0, err)
        return self.doc("handoffs", "HO-")

    FULL = {}

    CARD_OPTS = ("--goal", "--inputs", "--outputs", "--done-when", "--out-of-scope", "--hand-to", "--budget")

    def test_task_card_every_field_required_on_new(self):
        for opt in self.CARD_OPTS:
            rc, _, err = self.t("handoff", "new", "--from", "lead-programmer", "--to", "gameplay-programmer", "--slug", "x", *self.card(**{opt: None}))
            self.assertEqual(rc, 2, opt); self.assertIn("missing", err, opt)
        self.assertFalse([n for n in os.listdir(self.dir("handoffs")) if n.startswith("HO-")])   # nothing written

    def test_task_card_field_rules(self):
        bad = {"--inputs": "design/gdd/nothere.md", "--outputs": "Source/Game/", "--done-when": "it looks good",
               "--budget": "3", "--hand-to": "ghost", "--escalate-to": "ghost", "--supervisor": "qa-tester"}
        for opt, val in bad.items():
            rc, _, err = self.t("handoff", "new", "--from", "lead-programmer", "--to", "gameplay-programmer", "--slug", "x", *self.card(**{opt: val}))
            self.assertEqual(rc, 2, (opt, err))
        self.assertEqual(self.t("handoff", "new", "--from", "lead-programmer", "--to", "gameplay-programmer", "--slug", "x",
                                *self.card(**{"--inputs": "design/gdd/*.md"}))[0], 2)
        rc, _, err = self.t("handoff", "new", "--from", "lead-programmer", "--to", "gameplay-programmer", "--slug", "x",
                            *self.card(**{"--outputs": "../outside-the-project.cpp"}))   # output outside the project: refused
        self.assertEqual(rc, 2, err)

    def test_missing_input_is_a_gap_and_escalation_not_an_invention(self):
        """No-invention rule: a card naming a design doc that does not exist is refused; the path is gap + reject with a reason."""
        rc, _, err = self.t("handoff", "new", "--from", "lead-programmer", "--to", "gameplay-programmer", "--slug", "x",
                            *self.card(**{"--inputs": "design/gdd/not-written-yet.md"}))
        self.assertEqual(rc, 2); self.assertIn("does not exist", err)
        self.assertEqual(self.t("gap", "add", "--title", "GDD missing: design/gdd/not-written-yet.md", "--owner", "lead-programmer",
                                "--by", "gameplay-programmer", "--need", "the GDD section")[0], 0)
        fp, hid = self.new_handoff()
        self.fill(fp, **{"Open_questions_/_Otwarte_pytania": "Rejected: output outside the GDD; gap logged, escalated to lead-programmer."})
        self.assertEqual(self.t("handoff", "set", hid, "rejected", "--by", "gameplay-programmer")[0], 0)
        for ok in ("tests pass with exit 0", "Source/Game/Hero.cpp contains Jump()"):
            self.assertEqual(self.t("handoff", "new", "--from", "lead-programmer", "--to", "gameplay-programmer", "--slug", "y",
                                    *self.card(**{"--done-when": ok}))[0], 0, ok)

    def test_task_card_written_in_both_languages_with_level_and_supervisor(self):
        fp, hid = self.new_handoff()
        t = rf(fp)
        for h in ("Who / Kto", "Supervisor / Nadzorca", "Level / Poziom", "Goal / Cel", "Inputs / Wejście", "Outputs / Wyjście",
                  "Done when / Gotowe, gdy", "Out of scope / Poza zakresem", "Hand result to / Przekaż wynik do",
                  "Escalate to / Eskaluj do", "Attempt budget / Budżet prób"):
            self.assertIn("## " + h + "\n", t)
        self.assertIn("## Supervisor / Nadzorca\nlead-programmer", t)   # gameplay-programmer reports to lead-programmer
        self.assertIn("tier 3 - specialist", t)
        self.assertEqual(self.t("handoff", "check", hid)[0], 0)

    def test_handoff_empty_sections_one_by_one(self):
        fp, hid = self.new_handoff()
        self.assertEqual(self.t("handoff", "check", hid)[0], 0)
        base = rf(fp)
        for title in ("Goal / Cel", "Inputs / Wejście", "Done when / Gotowe, gdy", "Attempt budget / Budżet prób"):
            wf(fp, base)
            self.fill(fp, **{title.replace(" ", "_"): ""})
            rc, out, err = self.t("handoff", "set", hid, "accepted", "--by", "gameplay-programmer")
            self.assertEqual(rc, 2, title)
            self.assertIn(title, err)
            self.assertEqual(self.t("handoff", "check", hid)[0], 2, title)
        wf(fp, base)
        rc, out, err = self.t("handoff", "set", hid, "accepted", "--by", "gameplay-programmer")
        self.assertEqual(rc, 0, err)
        self.assertIn("status: accepted", rf(fp)); self.assertIn("status_set_by: gameplay-programmer", rf(fp))
        self.assertEqual(self.t("handoff", "set", hid, "done", "--by", "gameplay-programmer")[0], 0)

    def test_handoff_only_receiver_or_user_decides(self):
        fp, hid = self.new_handoff()
        for who in ("lead-programmer", "qa-lead", "producer"):
            rc, _, err = self.t("handoff", "set", hid, "accepted", "--by", who)
            self.assertEqual(rc, 2, who); self.assertIn("gameplay-programmer", err)
        rc, _, err = self.t("handoff", "set", hid, "accepted")                      # identity unknown: refuse, never guess
        self.assertEqual(rc, 2); self.assertIn("--by", err)
        self.assertEqual(self.t("handoff", "set", hid, "accepted", "--by", "ghost")[0], 2)
        self.assertEqual(self.t("handoff", "set", hid, "accepted", env={"CCGS_AGENT": "gameplay-programmer"})[0], 0)  # env identifies
        self.assertEqual(self.t("handoff", "set", hid, "open", "--by", "lead-programmer")[0], 0)  # sender may reopen
        self.assertEqual(self.t("handoff", "set", hid, "done", "--by", "user")[0], 0)

    def test_handoff_reject_needs_reason_and_self_handoff_refused(self):
        fp, hid = self.new_handoff()
        rc, _, err = self.t("handoff", "set", hid, "rejected", "--by", "gameplay-programmer")
        self.assertEqual(rc, 2); self.assertIn("Open questions", err)
        self.fill(fp, **{"Open_questions_/_Otwarte_pytania": "Rejected: acceptance criteria are not testable."})
        self.assertEqual(self.t("handoff", "set", hid, "rejected", "--by", "gameplay-programmer")[0], 0)
        self.assertEqual(self.t("handoff", "new", "--from", "qa-lead", "--to", "qa-lead", "--slug", "me")[0], 2)
        self.assertEqual(self.t("handoff", "set", "HO-nonexistent", "accepted", "--by", "user")[0], 2)
        self.assertEqual(self.t("handoff", "set", hid, "bogus", "--by", "user")[0], 2)

    # ---- (4) review
    def new_review(self, author="qa-tester"):
        self.assertEqual(self.t("review", "new", "--from", author, "--slug", "r", "--subject", "Test pass")[0], 0)
        return self.doc("reviews", "RV-")

    def complete_review(self, fp, tick=True):
        text = rf(fp)
        if tick:
            text = text.replace("- [ ]", "- [x]")
        wf(fp, text)
        self.fill(fp, Findings="No blockers. Evidence: tools/test_team.py run, 0 failures.", Verdict="approved - criteria met")

    def roles(self, rid_fp):
        fm = {}
        for ln in rf(rid_fp).split("---")[1].splitlines():
            if ":" in ln:
                k, v = ln.split(":", 1); fm[k.strip()] = v.strip()
        return fm

    def test_review_new_template_cannot_be_decided(self):
        fp, rid = self.new_review()
        fm = self.roles(fp)
        rc, _, err = self.t("review", "set", rid, "approved", "--by", fm["reviewer"])
        self.assertEqual(rc, 2); self.assertIn("Findings", err); self.assertIn("pending", rf(fp))
        self.assertEqual(self.t("review", "check", rid)[0], 2)

    def test_review_author_cannot_approve_and_only_assigned_people_can(self):
        fp, rid = self.new_review("qa-tester")
        self.complete_review(fp)
        fm = self.roles(fp)
        self.assertNotEqual(fm["reviewer"], "qa-tester"); self.assertNotEqual(fm["peer_reviewer"], "qa-tester")
        for who in ("qa-tester", "gameplay-programmer", "creative-director"):
            if who not in (fm["reviewer"], fm["peer_reviewer"]):
                rc, _, err = self.t("review", "set", rid, "approved", "--by", who)
                self.assertEqual(rc, 2, who)
        rc, _, err = self.t("review", "set", rid, "approved", "--by", "qa-tester")
        self.assertEqual(rc, 2); self.assertIn("own work", err)
        self.assertEqual(self.t("review", "set", rid, "approved")[0], 2)  # unknown identity
        rc, out, err = self.t("review", "set", rid, "approved", "--by", fm["reviewer"])
        self.assertEqual(rc, 0, err)
        self.assertIn("status: approved", rf(fp)); self.assertIn("status_set_by: " + fm["reviewer"], rf(fp))

    def test_review_peer_may_request_changes_but_not_approve(self):
        fp, rid = self.new_review("qa-tester")
        self.complete_review(fp)
        fm = self.roles(fp)
        if fm["peer_reviewer"] not in (fm["reviewer"], "user"):
            self.assertEqual(self.t("review", "set", rid, "approved", "--by", fm["peer_reviewer"])[0], 2)
            self.assertEqual(self.t("review", "set", rid, "changes-requested", "--by", fm["peer_reviewer"])[0], 0)

    def test_review_not_assessed_or_unticked_blocks_approval_only(self):
        fp, rid = self.new_review("qa-tester")
        self.complete_review(fp, tick=False)
        fm = self.roles(fp)
        rc, _, err = self.t("review", "set", rid, "approved", "--by", fm["reviewer"])
        self.assertEqual(rc, 2); self.assertIn("not ticked", err)
        self.assertEqual(self.t("review", "set", rid, "changes-requested", "--by", fm["reviewer"])[0], 0)
        wf(fp, rf(fp).replace("- [ ]", "- [x]").replace("- [x] Tests / validation evidence attached or referenced", "- [x] NOT ASSESSED - no tests exist"))
        rc, _, err = self.t("review", "set", rid, "approved", "--by", fm["reviewer"])
        self.assertEqual(rc, 2); self.assertIn("NOT ASSESSED", err)

    def test_review_new_rejects_unknown_author_and_self_or_subordinate_reviewer(self):
        self.assertEqual(self.t("review", "new", "--from", "nobody", "--slug", "x")[0], 2)
        hp = os.path.join(self.root, "production", "team", "hierarchy.json")
        h = jl(hp)
        def mutate(fn):
            d = json.loads(json.dumps(h)); fn(d["agents"])
            wf(hp, json.dumps(d))
            return self.t("review", "new", "--from", "qa-lead", "--slug", "bad")
        rc, _, err = mutate(lambda a: a["qa-lead"].update(reviewer="qa-lead"))
        self.assertEqual(rc, 2); self.assertIn("self-review", err)
        rc, _, err = mutate(lambda a: a["qa-lead"].update(peer_reviewer="qa-lead"))
        self.assertEqual(rc, 2); self.assertIn("self-review", err)
        rc, _, err = mutate(lambda a: a["qa-lead"].update(reviewer="qa-tester"))  # qa-tester reports to qa-lead
        self.assertEqual(rc, 2); self.assertIn("subordinate", err)
        rc, _, err = mutate(lambda a: a["qa-lead"].update(peer_reviewer="qa-tester"))  # direct report of the author
        self.assertEqual(rc, 2); self.assertIn("direct report", err)
        self.assertEqual([n for n in os.listdir(self.dir("reviews")) if n.startswith("RV-")], [])  # nothing created on error
        rc, _, err = mutate(lambda a: a["qa-lead"].update(reviewer="creative-director"))  # outside the chain: warning only (spec 3)
        self.assertEqual(rc, 0, err); self.assertIn("WARN", err)

    def test_every_real_hierarchy_agent_can_open_a_review(self):
        sys.path.insert(0, HERE)
        import team
        R = team.resolved(self.root)
        for n in R:
            rv, pr, err, _ = team.review_roles(self.root, R, n)
            self.assertEqual(err, [], n)

    # ---- (2) honest guard banner
    def test_brief_and_status_say_guard_is_advisory_without_identity(self):
        rc, out, _ = self.t("brief")
        self.assertIn("NOT identified", out); self.assertIn("ADVISORY ONLY", out)
        self.assertIn("ADVISORY ONLY", self.t("status")[1])
        rc, out, _ = self.t("brief", env={"CCGS_AGENT": "qa-lead"})
        self.assertIn("identified as 'qa-lead'", out); self.assertNotIn("ADVISORY ONLY", out)
        self.assertIn("OFF", self.t("brief", env={"CCGS_LOCK_MODE": "off"})[1])


class ReviewFixesTests(unittest.TestCase):
    """v1.3.0 draft: logic fixes of the review (set_field, gap ids, mutex)."""

    def setUp(self):
        patcher = unittest.mock.patch.dict(os.environ)
        patcher.start()
        self.addCleanup(patcher.stop)
        for v in ("CCGS_AGENT", "CLAUDE_PROJECT_DIR"):
            os.environ.pop(v, None)
        self.tmp = tempfile.TemporaryDirectory(prefix="fix test ")
        self.root = self.tmp.name
        make_project(self.root)
        self.t = lambda *a, **k: py(TEAM, "--root", self.root, *a, **k)
        self.assertEqual(self.t("workspaces")[0], 0)
        self.addCleanup(cleanup_tmp, self.tmp)

    def test_fix_set_field_keeps_backslashes(self):
        sys.path.insert(0, HERE)
        import team
        fp = os.path.join(self.root, "x.md")
        with open(fp, "w", encoding="utf-8") as f:
            f.write("---\nstatus: open\n---\nbody\n")
        team.set_field(fp, "status", r"C:\new\1 \g<0>")
        self.assertIn(r"status: C:\new\1 \g<0>", rf(fp))

    def test_fix_gap_ids_exact_match_and_title(self):
        gd = os.path.join(self.root, "production", "gaps")
        os.makedirs(gd, exist_ok=True)
        with open(os.path.join(gd, "GAP-notes.md"), "w", encoding="utf-8") as f:
            f.write("notes\n")                                                # used to crash the id allocation
        self.assertEqual(self.t("gap", "add", "--title", "a", "--owner", "producer")[0], 0)
        self.assertEqual(self.t("gap", "add", "--owner", "producer")[0], 2)    # no title: exit 2, not a traceback
        for i in range(2, 11):
            self.t("gap", "add", "--title", "g%d" % i, "--owner", "producer")
        self.assertEqual(self.t("gap", "set", "GAP-001", "filled", "--source", "user")[0], 0)      # GAP-001 vs GAP-010: exact id wins (filled needs a source)
        self.assertIn("status: filled", rf(os.path.join(gd, [n for n in os.listdir(gd) if n.startswith("GAP-001-")][0])))

    def test_fix_mutex_never_removes_a_foreign_guard(self):
        sys.path.insert(0, HERE)
        import team
        fp = os.path.join(self.root, "m.md")
        with team.mutex(fp):
            with open(fp + ".lck", "w") as f:                                   # someone else's guard replaced ours
                f.write('{"pid": 1, "host": "x", "token": "other", "t": 0}')
        self.assertTrue(os.path.exists(fp + ".lck"))


class NameRuleTests(unittest.TestCase):
    """Spec 5.5: agent names are exactly ^[a-z0-9][a-z0-9-]{0,63}$."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, HERE)
        import team
        cls.team = team

    def test_pattern_is_exact(self):
        self.assertEqual(self.team.NAME_RE.pattern, r"^[a-z0-9][a-z0-9-]{0,63}$")

    def test_rejects_invalid(self):
        for bad in ("Foo", "a.b", "a_b", "-x", "", "a" * 65, "a" * 100, "a b", "../x", "x/y"):
            with self.assertRaises(ValueError, msg=repr(bad)):
                self.team.check_name(bad)

    def test_accepts_valid(self):
        for ok in ("lead-programmer", "a", "0x", "a" * 64, "ai-programmer2"):
            self.assertEqual(self.team.check_name(ok), ok)

    def test_cli_rejects_bad_name_exit_2(self):
        with tempfile.TemporaryDirectory(prefix="name test ") as root:
            make_project(root)
            self.assertEqual(py(TEAM, "--root", root, "workspaces")[0], 0)
            self.assertEqual(py(TEAM, "--root", root, "journal", "Foo", "note", "x")[0], 2)


class GitignoreMigrationTests(unittest.TestCase):
    OLD = ["# team system runtime state", "production/locks/*.lock", "production/locks/*.tmp",
           "production/locks/*.dead-*", "production/memory/previous-day.md"]
    NEW = ["production/locks/*.lck", "production/locks/*.takeover", "production/locks/.guard-heartbeat"]

    def run_case(self, eol):
        with tempfile.TemporaryDirectory(prefix="gi test ") as root:
            gi = os.path.join(root, ".gitignore")
            wf(gi, eol.join(["bin/"] + self.OLD + ["# after"]) + eol)
            self.assertEqual(py(INIT, "--target", root)[0], 0)
            lines = open(gi, encoding="utf-8", newline="").read().splitlines()
            for l in self.NEW + self.OLD[1:]:
                self.assertEqual(lines.count(l), 1, l)
            self.assertEqual(lines.count("# team system runtime state"), 1)
            self.assertEqual(lines[-1], "# after")
            first = open(gi, "rb").read()
            self.assertEqual(py(INIT, "--target", root)[0], 0)
            self.assertEqual(open(gi, "rb").read(), first)
            if eol == "\r\n":
                self.assertNotIn(b"\n", first.replace(b"\r\n", b""))

    def test_old_block_gets_new_lines_lf(self):
        self.run_case("\n")

    def test_old_block_gets_new_lines_crlf(self):
        self.run_case("\r\n")


class GitignoreParityTests(unittest.TestCase):
    """team-init's GITIGNORE list and the kit repo's .gitignore runtime-state block must not drift apart."""
    MARK = "# team system runtime state"

    def repo_lines(self):
        lines = rf(os.path.join(KIT, ".gitignore")).splitlines()
        self.assertIn(self.MARK, lines)
        out = []
        for l in lines[lines.index(self.MARK) + 1:]:
            s = l.strip()
            if s and not s.startswith("#"):
                out.append(s)
        return out

    def test_empty_project_has_every_repo_line_and_rerun_is_noop(self):
        repo = self.repo_lines()
        with tempfile.TemporaryDirectory(prefix="gi parity ") as root:
            self.assertEqual(py(INIT, "--target", root)[0], 0)
            gi = os.path.join(root, ".gitignore")
            got = rf(gi).splitlines()
            self.assertEqual(got.count(self.MARK), 1)
            for l in repo:
                if l.startswith("_wylaczone"):
                    continue  # kit-local, not part of the team system
                self.assertIn(l, got, "team-init does not write " + l)
            for l in ("production/*.lck", "production/*.tmp", "production/locks/*.lck"):
                self.assertIn(l, got)
            for l in got:
                if l.strip() and not l.startswith("#"):
                    self.assertIn(l, repo, "team-init writes a line missing from the repo .gitignore: " + l)
            first = open(gi, "rb").read()
            self.assertEqual(py(INIT, "--target", root)[0], 0)
            self.assertEqual(open(gi, "rb").read(), first)


class InitTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="init test ")
        self.root = self.tmp.name

    def tearDown(self):
        cleanup_tmp(self.tmp)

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
        team_dirs = os.listdir(os.path.join(self.root, "production", "team"))
        self.assertEqual(team_dirs.count("ue-gas-specialist"), 1)  # agents of the project engine (unreal) get a workspace
        self.assertEqual(sum(1 for n in team_dirs if n.startswith("godot-")), 0)  # disabled Godot agents are not invented
        s = json.loads(rf(os.path.join(self.root, ".claude", "settings.json")))
        self.assertEqual(len(s["hooks"]["PreToolUse"]), 3)  # Write/Edit/NotebookEdit, MCP write tools, Bash/PowerShell
        guards = [h for g in s["hooks"]["PreToolUse"] for h in g["hooks"] if "lock-guard.sh" in h["command"]]
        self.assertEqual(len(guards), 3)
        self.assertTrue(all(h.get("onFailure") == "block" for h in guards))      # fail-closed (Claude Code hooks docs, v2.1.295+)
        self.assertIn("mcp__.*__(write|edit|create|move|delete|remove|rename).*", [g["matcher"] for g in s["hooks"]["PreToolUse"]])
        self.assertIn("PowerShell(python tools/step.py *)", s["permissions"]["allow"])
        before = self.snapshot()
        rc, out, _ = self.init("--patch-agents")
        self.assertEqual(rc, 0)
        again = self.snapshot()
        self.assertEqual(before, again)
        rc, out, _ = self.init()
        self.assertEqual(self.snapshot(), again)

    def test_empty_project_validates_with_zero_errors(self):
        rc, out, err = self.init()
        self.assertEqual(rc, 0, err)
        rc, out, err = py(TEAM, "--root", self.root, "validate")
        self.assertEqual(rc, 0, out + err)
        self.assertIn("validate: 0 error(s)", out)
        h = json.loads(rf(os.path.join(self.root, "production", "team", "hierarchy.json")))["agents"]
        sd = os.path.join(self.root, ".claude", "skills")
        for n, v in h.items():
            for s in v["skills"]:
                self.assertTrue(os.path.isfile(os.path.join(sd, s, "SKILL.md")), (n, s))
        self.assertFalse(any(s.startswith("ue-") for v in h.values() for s in v["skills"]))

    def test_existing_hierarchy_not_rewritten_and_missing_engine_skill_is_warning(self):
        hp = os.path.join(self.root, "production", "team", "hierarchy.json")
        user = json.loads(rf(os.path.join(KIT, "production", "team", "hierarchy.json")))
        user["agents"]["qa-tester"]["skills"] = ["ue-nonexistent"]
        wf(hp, json.dumps(user, indent=1))
        before = rf(hp)
        self.assertEqual(self.init()[0], 0)
        self.assertEqual(rf(hp), before)  # user file untouched
        rc, out, err = py(TEAM, "--root", self.root, "validate")
        self.assertEqual(rc, 0, out + err)  # kit-only project: missing engine skill is a warning
        self.assertIn("WARN  qa-tester: skill ue-nonexistent is not installed", out)
        os.makedirs(os.path.join(self.root, ".claude", "skills", "ue-something"))  # engine pack present => real error
        rc, out, _ = py(TEAM, "--root", self.root, "validate")
        self.assertEqual(rc, 1)
        shutil.rmtree(os.path.join(self.root, ".claude", "skills", "ue-something"))
        user["agents"]["qa-tester"]["skills"] = ["day-start", "no-such-kit-skill"]
        wf(hp, json.dumps(user, indent=1))
        self.assertEqual(py(TEAM, "--root", self.root, "validate")[0], 0)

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

    def test_review_fix_ask_allowed_and_new_rules_in_claude_block(self):
        self.assertEqual(self.init()[0], 0)
        allow = json.loads(rf(os.path.join(self.root, ".claude", "settings.json")))["permissions"]["allow"]
        for x in ("Bash(python tools/ask.py *)", "Bash(py tools/ask.py *)", "PowerShell(python tools/ask.py *)"):
            self.assertIn(x, allow)
        claude = rf(os.path.join(self.root, "CLAUDE.md"))
        for x in ("Before any task:", "tools/ask.py find|ask", "No invention / Zakaz wymyślania", "production/{team,journal,handoffs,reviews,gaps,questions,memory,locks}/"):
            self.assertIn(x, claude)

    def test_review_fix_malformed_hooks_do_not_crash(self):
        fp = os.path.join(self.root, ".claude", "settings.json")
        wf(fp, json.dumps({"hooks": {"PreToolUse": "not a list"}}))
        before = rf(fp)
        rc, out, err = self.init()
        self.assertEqual(rc, 0, err); self.assertNotIn("Traceback", err)
        self.assertIn("SKIPPED", out)
        self.assertEqual(rf(fp), before)

    def test_review_fix_hooks_kept_when_permissions_is_not_an_object(self):
        fp = os.path.join(self.root, ".claude", "settings.json")
        wf(fp, json.dumps({"permissions": ["x"]}))
        rc, out, err = self.init()
        self.assertEqual(rc, 0, err)
        s = json.loads(rf(fp))
        self.assertEqual(s["permissions"], ["x"])                                   # left as is
        self.assertTrue(any("lock-guard.sh" in h["command"] for g in s["hooks"]["PreToolUse"] for h in g["hooks"]))  # hooks still merged

    def test_review_fix_patch_agents_with_bom_or_damaged_hierarchy(self):
        wf(os.path.join(self.root, ".claude", "agents", "producer.md"), "---\nname: producer\ndescription: p\n---\nBody\n")
        hp = os.path.join(self.root, "production", "team", "hierarchy.json")
        wf(hp, "\ufeff" + json.dumps({"agents": {"producer": {"tier": 1, "reports_to": ["user"], "skills": ["day-start"]}}}))
        rc, out, err = self.init("--patch-agents")
        self.assertEqual(rc, 0, err); self.assertNotIn("Traceback", err)
        self.assertIn("team-system:start", rf(os.path.join(self.root, ".claude", "agents", "producer.md")))
        wf(os.path.join(self.root, ".claude", "agents", "writer.md"), "---\nname: writer\ndescription: w\n---\nBody\n")
        wf(hp, "{ damaged")
        rc, out, err = self.init("--patch-agents")
        self.assertNotIn("Traceback", err)
        self.assertIn("team-system:start", rf(os.path.join(self.root, ".claude", "agents", "writer.md")))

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
        cmds = [(g.get("matcher"), h["command"]) for g in s["hooks"]["PreToolUse"] for h in g["hooks"]]
        self.assertEqual(len(cmds), len(set(cmds)))
        self.assertTrue(all(h.get("onFailure") == "block" for g in s["hooks"]["PreToolUse"] for h in g["hooks"]))  # legacy guard upgraded
        self.assertEqual(len(s["hooks"]["SessionStart"]), 1)



class DenyMergeTests(unittest.TestCase):
    """team-init merges a safe permissions.deny list (the project's validate-push.sh only warns on force pushes)."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="deny test ")
        self.root = self.tmp.name
        self.sp = os.path.join(self.root, ".claude", "settings.json")
        self.addCleanup(cleanup_tmp, self.tmp)

    def init(self, *a):
        return py(INIT, "--target", self.root, *a)

    def settings(self):
        return json.loads(rf(self.sp).lstrip("\ufeff"))

    MUST = ["Bash(rm -rf *)", "Bash(git push --force*)", "Bash(git push -f *)", "Bash(git push * +*)", "Bash(git reset --hard*)", "Bash(git clean* -f*)",
            "Bash(git clean* -df*)", "PowerShell(git push --force*)", "PowerShell(git reset --hard*)", "PowerShell(Remove-Item *-Recurse*)"]

    def test_empty_project_gets_deny_and_rerun_is_noop(self):
        rc, out, err = self.init()
        self.assertEqual(rc, 0, err)
        deny = self.settings()["permissions"]["deny"]
        for m in self.MUST:
            self.assertIn(m, deny)
        self.assertEqual(len(deny), len(set(deny)))
        self.assertIn("deny rule(s)", out)
        before = rf(self.sp)
        rc, out2, _ = self.init()
        self.assertEqual(rf(self.sp), before)
        self.assertNotIn("settings.json", out2)  # reported as unchanged
        self.assertFalse(os.path.exists(self.sp + ".bak-team-init"))  # nothing existed before: no backup to make

    def test_existing_user_rules_are_kept_and_original_is_backed_up(self):
        user = {"model": "x", "permissions": {"allow": ["Bash(npm test)"], "deny": ["Bash(curl *)", "Read(./secrets/**)"], "ask": ["Bash(git push origin main)"], "defaultMode": "plan"},
                "hooks": {"PostToolUse": [{"matcher": "Write", "hooks": [{"type": "command", "command": "echo hi"}]}]}}
        wf(self.sp, json.dumps(user, indent=1))
        original = rf(self.sp)
        self.assertEqual(self.init()[0], 0)
        s = self.settings()
        self.assertEqual(s["permissions"]["deny"][:2], ["Bash(curl *)", "Read(./secrets/**)"])  # user order and rules first
        self.assertEqual(s["permissions"]["defaultMode"], "plan"); self.assertEqual(s["permissions"]["ask"], user["permissions"]["ask"])
        self.assertIn("Bash(npm test)", s["permissions"]["allow"]); self.assertEqual(s["model"], "x")
        self.assertEqual(s["hooks"]["PostToolUse"], user["hooks"]["PostToolUse"])
        for m in self.MUST:
            self.assertIn(m, s["permissions"]["deny"])
        self.assertEqual(rf(self.sp + ".bak-team-init"), original)
        self.assertEqual(self.init()[0], 0)
        self.assertEqual(rf(self.sp + ".bak-team-init"), original)  # the first backup is never replaced

    def test_user_explicit_allow_or_ask_of_an_entry_is_respected(self):
        wf(self.sp, json.dumps({"permissions": {"allow": ["Bash(git reset --hard*)"], "ask": ["Bash(rm -rf *)"]}}))
        rc, out, _ = self.init()
        self.assertEqual(rc, 0)
        s = self.settings()["permissions"]
        self.assertNotIn("Bash(git reset --hard*)", s["deny"]); self.assertNotIn("Bash(rm -rf *)", s["deny"])
        self.assertIn("skipped", out)
        self.assertIn("Bash(git push --force*)", s["deny"])

    def test_existing_deny_entries_not_duplicated(self):
        wf(self.sp, json.dumps({"permissions": {"deny": ["Bash(git push --force*)", "Bash(rm -rf *)"]}}))
        self.assertEqual(self.init()[0], 0)
        deny = self.settings()["permissions"]["deny"]
        self.assertEqual(deny.count("Bash(git push --force*)"), 1); self.assertEqual(deny.count("Bash(rm -rf *)"), 1)

    def test_opt_out_dry_run_no_settings_and_broken_files(self):
        self.assertEqual(self.init("--no-deny")[0], 0)
        self.assertNotIn("deny", self.settings()["permissions"])
        self.assertEqual(self.init()[0], 0)  # later run without the flag adds them
        self.assertIn("Bash(git push --force*)", self.settings()["permissions"]["deny"])
        with tempfile.TemporaryDirectory(prefix="deny2 ") as r2:
            self.assertEqual(py(INIT, "--target", r2, "--no-settings")[0], 0)
            self.assertFalse(os.path.exists(os.path.join(r2, ".claude", "settings.json")))
        with tempfile.TemporaryDirectory(prefix="deny3 ") as r3:
            self.assertEqual(py(INIT, "--target", r3, "--dry-run")[0], 0)
            self.assertEqual(os.listdir(r3), [])
        with tempfile.TemporaryDirectory(prefix="deny4 ") as r4:
            wf(os.path.join(r4, ".claude", "settings.json"), "{ nope")
            self.assertEqual(py(INIT, "--target", r4)[0], 0)
            self.assertEqual(rf(os.path.join(r4, ".claude", "settings.json")), "{ nope")
        with tempfile.TemporaryDirectory(prefix="deny5 ") as r5:  # wrong types must not crash or be rewritten
            wf(os.path.join(r5, ".claude", "settings.json"), json.dumps({"permissions": {"allow": "oops"}}))
            rc, out, _ = py(INIT, "--target", r5)
            self.assertEqual(rc, 0); self.assertIn("SKIPPED", out)
            self.assertEqual(json.loads(rf(os.path.join(r5, ".claude", "settings.json")))["permissions"]["allow"], "oops")

    def test_deny_patterns_actually_match_dangerous_commands_and_spare_safe_ones(self):
        import fnmatch
        sys.path.insert(0, HERE)
        import importlib.util
        spec = importlib.util.spec_from_file_location("team_init", INIT)
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        pats = [d[len("Bash("):-1] for d in m.DENY if d.startswith("Bash(")]
        hit = lambda c: any(fnmatch.fnmatchcase(c, p) for p in pats)
        for c in ("rm -rf /tmp/x", "rm -fr build", "git push --force", "git push -f origin main", "git push origin main --force", "git push origin +main",
                  "git push --force-with-lease origin main", "git reset --hard HEAD~1", "git clean -fd", "git clean -xdf", "git clean -f", "git -C repo push --force"):
            self.assertTrue(hit(c), c)
        for c in ("git push origin main", "git push -u origin feature", "git status", "git reset --soft HEAD~1", "git clean -n", "git clean -nd", "rm file.txt", "rm -r build",
                  "git commit -m fix", "git log --oneline", "ls -la"):
            self.assertFalse(hit(c), c)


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
        cleanup_tmp(self.tmp)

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
        for stdin in (b"", b"{}", b"[1]", b'{"tool_input":{"file_path":""}}'):
            self.assertEqual(self.hook("lock-guard.sh", stdin)[0], 0, stdin)
        self.assertEqual(self.hook("lock-guard.sh", b"garbage")[0], 2)  # unreadable payload: fail-closed (v1.3.0 draft)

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

    def test_no_python_is_fail_closed(self):
        if os.name == "nt":
            self.skipTest("cannot hide python on Windows PATH reliably")
        rc, out, err = self.hook("lock-guard.sh", b"{}", env={"PATH": "/nonexistent"})
        self.assertEqual(rc, 2)                     # v1.3.0 draft: fail-closed
        self.assertIn("fail-closed", err)
        self.assertEqual(self.hook("lock-guard.sh", b"{}", env={"PATH": "/nonexistent", "CCGS_LOCK_MODE": "off"})[0], 0)

    def test_missing_locks_py_or_crash_is_fail_closed(self):
        ev = json.dumps({"tool_name": "Edit", "tool_input": {"file_path": os.path.join(self.root, "Source", "x.cpp")}}).encode()
        self.assertEqual(self.hook("lock-guard.sh", b"not json")[0], 2)                 # unreadable payload
        lp = os.path.join(self.root, "tools", "locks.py")
        os.replace(lp, lp + ".moved")
        try:
            rc, _, err = self.hook("lock-guard.sh", ev)
            self.assertEqual(rc, 2)
            self.assertIn("not found", err)
            with open(lp, "w", encoding="utf-8") as f:
                f.write("import sys\nsys.exit(7)\n")                                    # a crashing guard (exit 7)
            rc, _, err = self.hook("lock-guard.sh", ev, "guard-bash")
            self.assertEqual(rc, 2)
            self.assertIn("exit code 7", err)
            self.assertEqual(self.hook("lock-guard.sh", ev, env={"CCGS_LOCK_MODE": "OFF"})[0], 0)
        finally:
            os.replace(lp + ".moved", lp)

    def test_team_start_banner_and_no_stdin_read(self):
        rc, out, _ = self.hook("team-start.sh", None)
        self.assertEqual(rc, 0)
        self.assertIn("/day-start", out)
        self.assertTrue(os.path.isfile(os.path.join(self.root, "production", "memory", "previous-day.md")))

    def test_team_start_banner_is_honest_about_unidentified_caller(self):
        rc, out, _ = self.hook("team-start.sh", None)
        self.assertIn("ADVISORY ONLY", out)
        rc, out, _ = self.hook("team-start.sh", None, env={"CCGS_AGENT": "qa-lead"})
        self.assertIn("identified as 'qa-lead'", out)

    def test_guard_bash_blocks_shell_write_onto_foreign_lock_via_hook(self):
        os.makedirs(os.path.join(self.root, "Source"))
        py(os.path.join(self.root, "tools", "locks.py"), "--root", self.root, "acquire", "Source/A B.cpp", "--owner", "x", "--task", "T")
        ev = lambda c, who="y": json.dumps({"tool_input": {"command": c}, "agent_type": who}).encode()
        self.assertEqual(self.hook("lock-guard.sh", ev('sed -i "s/a/b/" "Source/A B.cpp"'), "guard-bash")[0], 2)
        self.assertEqual(self.hook("lock-guard.sh", ev('echo hi >> "Source/A B.cpp"'), "guard-bash")[0], 2)
        self.assertEqual(self.hook("lock-guard.sh", ev('echo hi >> "Source/A B.cpp"', "x"), "guard-bash")[0], 0)
        self.assertEqual(self.hook("lock-guard.sh", ev('echo hi >> Source/Other.cpp'), "guard-bash")[0], 0)
        self.assertEqual(self.hook("lock-guard.sh", ev('echo KEY=1 >> .env'), "guard-bash")[0], 2)   # protected default
        self.assertEqual(self.hook("lock-guard.sh", json.dumps({"tool_input": {"file_path": os.path.join(self.root, ".env")}, "agent_type": "y"}).encode())[0], 2)

    def test_team_start_without_tools_is_silent(self):
        os.remove(os.path.join(self.root, "tools", "team.py"))
        self.assertEqual(self.hook("team-start.sh", None)[0], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
