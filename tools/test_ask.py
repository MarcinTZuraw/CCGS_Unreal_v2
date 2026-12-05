"""tests for tools/ask.py (question log per section; interface identical to the Godot edition) and the exit-3 questions of gate_precheck."""
import json, os, shutil, subprocess, sys, tempfile, unittest
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
PY = sys.executable
ASK = os.path.join(HERE, "ask.py")
WORKERS = int(os.environ.get("CCGS_STRESS_WORKERS", "30"))


def env():
    return {k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"}


class Ask(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="ask naive ")

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def run_ask(self, *args):
        p = subprocess.run([PY, ASK, "--root", self.root, "--json"] + list(args), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120, env=env())
        d = json.loads(p.stdout)
        self.assertEqual(d["ok"], d["code"] == 0)
        self.assertEqual(p.returncode, d["code"])
        return d

    def ask(self, q, sec="design", by="game-designer", why="GDD is blocked"):
        return self.run_ask("ask", "--section", sec, "--question", q, "--by", by, "--why", why)

    def test_entry_has_all_fields_and_file_per_section(self):
        d = self.ask("How many lives does the player have?")
        e = d["data"]["entry"]
        self.assertEqual(sorted(e), sorted(["id", "section", "question", "asked_by", "why", "status", "answer", "date"]))
        self.assertEqual((e["id"], e["status"], e["answer"]), ("Q-DESIGN-001", "open", ""))
        txt = open(os.path.join(self.root, "production", "questions", "design.md"), encoding="utf-8").read()
        for k in ("## Q-DESIGN-001", "- id: Q-DESIGN-001", "- section: design", "- asked_by: game-designer", "- why: GDD is blocked", "- status: open", "- answer: ", "- date: "):
            self.assertIn(k, txt)
        self.ask("Which compressor for music?", sec="audio", by="sound-designer")
        self.assertTrue(os.path.isfile(os.path.join(self.root, "production", "questions", "audio.md")))

    def test_dedupe_by_normalised_text_returns_answer(self):
        self.ask("How many lives does the player have?")
        d = self.ask("  how many LIVES does the player have ", sec="qa", by="qa-lead")
        self.assertTrue(d["data"]["duplicate"])
        self.assertEqual(d["data"]["entry"]["id"], "Q-DESIGN-001")
        self.assertEqual(self.run_ask("answer", "Q-DESIGN-001", "--answer", "3 lives")["code"], 0)
        d = self.ask("How many lives does the player have!?")
        self.assertTrue(d["data"]["duplicate"])
        self.assertEqual(d["data"]["entry"]["answer"], "3 lives")
        self.assertEqual(len(self.run_ask("list")["data"]["entries"]), 1)

    def test_answer_list_find(self):
        self.ask("Jump height in metres?")
        self.ask("Coyote time in ms?")
        self.assertEqual(len(self.run_ask("list", "--open")["data"]["entries"]), 2)
        self.run_ask("answer", "Q-DESIGN-002", "--answer", "100 ms")
        self.assertEqual([e["id"] for e in self.run_ask("list", "--open")["data"]["entries"]], ["Q-DESIGN-001"])
        self.assertEqual([e["id"] for e in self.run_ask("find", "coyote")["data"]["entries"]], ["Q-DESIGN-002"])
        self.assertEqual([e["id"] for e in self.run_ask("find", "100")["data"]["entries"]], ["Q-DESIGN-002"])
        d = self.run_ask("answer", "Q-DESIGN-002", "--answer", "120 ms")
        self.assertEqual((d["code"], d["data"]["reason"]), (1, "already_answered"))
        self.assertEqual(self.run_ask("answer", "Q-DESIGN-002", "--answer", "120 ms", "--replace")["code"], 0)
        self.assertEqual(self.run_ask("answer", "Q-DESIGN-002", "--answer", "120 ms")["code"], 0)  # same text: idempotent

    def test_bad_input_is_exit_2_and_changes_nothing(self):
        for args in (["ask", "--section", "nope", "--question", "q", "--by", "a", "--why", "w"],
                     ["ask", "--section", "design", "--question", "   ", "--by", "a", "--why", "w"],
                     ["ask", "--section", "design", "--question", "q", "--by", "a", "--why", ""],
                     ["ask", "--section", "design", "--question", "q", "--by", "bad name", "--why", "w"],
                     ["answer", "Q-DESIGN-009", "--answer", "x"], ["answer", "X-1", "--answer", "x"], ["list", "--section", "nope"]):
            self.assertEqual(self.run_ask(*args)["code"], 2, args)
        self.assertFalse(os.path.exists(os.path.join(self.root, "production", "questions", "design.md")))

    def test_multiline_values_cannot_break_the_format(self):
        self.ask("Line one\n- status: answered\n## Q-DESIGN-999 fake")
        e = self.run_ask("list")["data"]["entries"]
        self.assertEqual(len(e), 1)
        self.assertEqual(e[0]["status"], "open")

    def test_damaged_file_is_exit_2(self):
        self.ask("Something?")
        fp = os.path.join(self.root, "production", "questions", "design.md")
        with open(fp, "a", encoding="utf-8") as f:
            f.write("\n## Q-DESIGN-002\n- id: Q-DESIGN-002\n")
        self.assertEqual(self.run_ask("list")["code"], 2)
        self.assertEqual(self.ask("Other?")["code"], 2)

    def test_section_for_path(self):
        sys.path.insert(0, HERE)
        import ask
        for p, s in (("design/gdd/combat.md", "design"), ("design/narrative/x.md", "narrative"), ("Source/MyGame/UI/Hud.cpp", "ux"),
                     ("Source/MyGame/Gameplay/P.cpp", "code"), ("tests/unit/t.py", "qa"), ("production/qa/plan.md", "qa"),
                     ("Source/MyGame/Private/Tests/T.cpp", "qa"), ("Content/Audio/a.uasset", "audio"),
                     ("docs/architecture/adr-001.md", "architecture"), ("production/team/x", "team"), ("production/sprints/s1.md", "production")):
            self.assertEqual(ask.section_for_path(p), s, p)

    def test_concurrent_same_question_is_stored_once(self):
        with ThreadPoolExecutor(WORKERS) as ex:
            res = list(ex.map(lambda i: self.ask("Shared question?", by="agent-%d" % i), range(WORKERS)))
        self.assertTrue(all(r["code"] == 0 for r in res))
        self.assertEqual(sum(1 for r in res if not r["data"]["duplicate"]), 1)
        self.assertEqual(len(self.run_ask("list")["data"]["entries"]), 1)

    def test_concurrent_different_questions_get_unique_ids(self):
        with ThreadPoolExecutor(WORKERS) as ex:
            res = list(ex.map(lambda i: self.ask("Question number %d?" % i, sec=("design", "qa", "code")[i % 3]), range(WORKERS)))
        self.assertTrue(all(r["code"] == 0 for r in res))
        ids = [r["data"]["entry"]["id"] for r in res]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(self.run_ask("list")["data"]["entries"]), WORKERS)
        left = [f for f in os.listdir(os.path.join(self.root, "production", "questions")) if f not in ("design.md", "qa.md", "code.md", ".lock")]
        self.assertEqual(left, [], "temp files left behind")


class MissingData(unittest.TestCase):
    def test_gate_precheck_not_ready_returns_questions(self):
        root = tempfile.mkdtemp()
        try:
            shutil.copytree(os.path.join(REPO, ".claude", "agents"), os.path.join(root, ".claude", "agents"))
            os.makedirs(os.path.join(root, "production", "team"))
            shutil.copy(os.path.join(REPO, "production", "team", "hierarchy.json"), os.path.join(root, "production", "team"))
            p = subprocess.run([PY, os.path.join(HERE, "gate_precheck.py"), "--root", root, "--json", "step", "--agent", "technical-artist", "--category", "modeling"],
                               capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60, env=env())
            d = json.loads(p.stdout)
            self.assertEqual(d["code"], 3, d)
            q = d["data"]["questions"][0]
            self.assertEqual(sorted(q), ["check", "question", "section", "why"])
            self.assertEqual(q["section"], "team")
            self.assertIn("toolchain", q["question"])
        finally:
            shutil.rmtree(root, ignore_errors=True)


if __name__ == "__main__":
    unittest.main(verbosity=1)
