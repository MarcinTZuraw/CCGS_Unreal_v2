"""Checks the author-scenario pipeline data (.claude/docs/scenario/scenario-pipeline.yaml)
and its example: one owner per artifact and per path, stage order and inputs, no cycles,
scenario ids, real agents, rule wiring. Stdlib only."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / ".claude" / "docs" / "scenario"
DATA = DOC / "scenario-pipeline.yaml"
EXAMPLE_SCENARIO = DOC / "example" / "scenario.example.md"
EXAMPLE_PLAN = DOC / "example" / "plan.example.json"
TEMPLATE = ROOT / ".claude" / "docs" / "templates" / "author-scenario.md"
RULE = ROOT / ".claude" / "rules" / "author-scenario.md"
PROTOCOL = ROOT / ".claude" / "rules" / "team-protocol.md"
AGENTS_DIR = ROOT / ".claude" / "agents"
HIERARCHY = ROOT / "production" / "team" / "hierarchy.json"


def load_jsonish(path):
    text = "\n".join(l for l in path.read_text(encoding="utf-8").splitlines() if not l.lstrip().startswith("#"))
    return json.loads(text)


def glob_regex(pattern, agents):
    out, i = "", 0
    agent_alt = "(?:" + "|".join(re.escape(a) for a in agents) + ")"
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out += "(?:[^/]+/)*"; i += 3
        elif pattern.startswith("**", i):
            out += ".*"; i += 2
        elif pattern.startswith("{agent}", i):
            out += agent_alt; i += len("{agent}")
        elif pattern[i] == "*":
            out += "[^/]*"; i += 1
        else:
            out += re.escape(pattern[i]); i += 1
    return re.compile("^" + out + "$")


def real_agents():
    names = {p.stem for p in AGENTS_DIR.glob("*.md")}
    if HIERARCHY.exists():
        h = json.loads(HIERARCHY.read_text(encoding="utf-8"))
        node = h.get("agents", h) if isinstance(h, dict) else h
        found = set(node) if isinstance(node, dict) else {a.get("id") or a.get("name") for a in node if isinstance(a, dict)}
        found.discard(None)
        if found:
            names &= found
    return names


def scenario_ids(path):
    ids = []
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^#{2,4} (SC-[A-Z]+|A\d{2}(?:\.C\d{2}(?:\.S\d{2})?)?) [-\u2014] ", line)
        if m:
            ids.append(m.group(1))
    return ids


class Pipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = load_jsonish(DATA)
        cls.agents = real_agents()
        cls.arts = {a["id"]: a for a in cls.d["artifacts"]}
        cls.stages = cls.d["stages"]
        cls.order = {s["id"]: i for i, s in enumerate(cls.stages)}
        cls.matchers = {a["id"]: ([glob_regex(p, cls.agents) for p in a["paths"]], [glob_regex(p, cls.agents) for p in a["exclude"]])
                        for a in cls.d["artifacts"]}

    def owners_of(self, path):
        hits = []
        for aid, (inc, exc) in self.matchers.items():
            if any(r.match(path) for r in inc) and not any(r.match(path) for r in exc):
                hits.append(aid)
        return hits

    def test_agents_known(self):
        self.assertEqual(len(self.agents), 40)
        self.assertEqual(set(self.d["agent_access"]) - {"user"}, self.agents)

    def test_ids_unique_and_wellformed(self):
        ids = [a["id"] for a in self.d["artifacts"]]
        self.assertEqual(len(ids), len(set(ids)))
        for i in ids:
            self.assertRegex(i, r"^[a-z0-9]+(-[a-z0-9]+)*$")
        sids = [s["id"] for s in self.stages]
        self.assertEqual(len(sids), len(set(sids)))
        for s in self.stages:
            self.assertRegex(s["id"], r"^[a-z-]+\.[a-z-]+$")
            self.assertEqual(s["phase"], s["id"].split(".")[0])

    def test_one_owner_per_artifact_and_real(self):
        for a in self.d["artifacts"]:
            self.assertIsInstance(a["owner"], str, a["id"])
            self.assertIn(a["owner"], self.agents | {"user", "{agent}"}, a["id"])
            for r in a["proposers"] + (a["readers"] if isinstance(a["readers"], list) else []):
                self.assertIn(r, self.agents | {"user"}, a["id"])
            if a["owner"] == "user":
                self.assertEqual(a["kind"], "author", a["id"])

    def test_every_path_has_one_owner(self):
        for a in self.d["artifacts"]:
            self.assertTrue(a["samples"], a["id"])
            for p in a["samples"]:
                self.assertEqual(self.owners_of(p), [a["id"]], p)

    def test_overlap_probe(self):
        probes = ["design/gdd/game-concept.md", "design/gdd/movement.md", "design/narrative/world/x.md", "design/narrative/notes.md",
                  "Source/Game/Net/Rep.cpp", "Source/Game/Foo.cpp", "Content/UI/W.uasset", "production/qa/perf/a.md",
                  "production/team/producer/proposals/scenario/SP-0002-x.md", "production/team/qa-lead/notes.md", "production/sprints/sprint-02.md",
                  "design/scenario/scenario.md", "production/truth/scenario-approval.json", "production/random.md"]
        for p in probes:
            self.assertEqual(len(self.owners_of(p)), 1, (p, self.owners_of(p)))

    def test_stages(self):
        self.assertEqual(self.stages[0]["id"], "author.scenario")
        self.assertEqual(self.stages[0]["owner"], "user")
        catalog = (ROOT / ".claude" / "docs" / "workflow-catalog.yaml").read_text(encoding="utf-8")
        produced = {}
        for s in self.stages:
            self.assertIn(s["owner"], self.agents | {"user"}, s["id"])
            self.assertTrue(s["outputs"], s["id"])
            if s["catalog_step"]:
                self.assertIn("id: " + s["catalog_step"], catalog, s["id"])
            for o in s["outputs"]:
                self.assertIn(o, self.arts, s["id"])
                self.assertNotIn(o, produced, "artifact produced twice: " + o)
                produced[o] = s["id"]
                self.assertEqual(self.arts[o]["produced_by"], s["id"], o)
        for a in self.d["artifacts"]:
            if a["produced_by"] is not None:
                self.assertEqual(produced.get(a["id"]), a["produced_by"], a["id"])
        for s in self.stages:
            for i in s["inputs"]:
                self.assertIn(i, produced, (s["id"], i))
                self.assertLess(self.order[produced[i]], self.order[s["id"]], (s["id"], i))
            self.assertEqual(sorted(s["hand_to"]), sorted(t["id"] for t in self.stages if t is not s and set(s["outputs"]) & set(t["inputs"])))

    def test_no_cycles(self):
        prod = {o: s["id"] for s in self.stages for o in s["outputs"]}
        graph = {s["id"]: {prod[i] for i in s["inputs"]} for s in self.stages}
        state = {}

        def visit(n):
            state[n] = 1
            for m in graph[n]:
                self.assertNotEqual(state.get(m), 1, "cycle at " + m)
                if m not in state:
                    visit(m)
            state[n] = 2
        for n in graph:
            if n not in state:
                visit(n)

    def test_agent_access_consistent(self):
        for ag, acc in self.d["agent_access"].items():
            self.assertEqual(acc["owns_artifacts"], [a["id"] for a in self.d["artifacts"] if a["owner"] == ag], ag)
            for p in acc["owns_paths"]:
                self.assertNotIn("{agent}", p)
            self.assertEqual(acc["stages"], [s["id"] for s in self.stages if s["owner"] == ag], ag)
        self.assertEqual(self.d["agent_access"]["user"]["owns_artifacts"], ["author-scenario", "scenario-approval", "project-truth"])
        for ag in self.agents:
            for p in self.d["agent_access"][ag]["owns_paths"]:
                self.assertFalse(p.startswith("design/scenario/") or p.startswith("production/truth/"), (ag, p))

    def test_scenario_spec(self):
        sp = self.d["scenario_spec"]
        v = sp["scenario_version"]
        self.assertRegex(v["example"], v["regex"])
        self.assertNotRegex(v["draft_value"], v["regex"])
        for k in ("act", "chapter", "scene"):
            self.assertRegex(sp["section_ids"][k]["example"], sp["section_ids"][k]["regex"])
        self.assertIn("Only the human author approves", self.d["author_rule"])

    def check_scenario(self, path, approved):
        sp = self.d["scenario_spec"]
        text = path.read_text(encoding="utf-8")
        first = text.splitlines()[0]
        m = re.match(r"^<!-- scenario_version: (\S+) -->$", first)
        self.assertTrue(m, path)
        if approved:
            self.assertRegex(m.group(1), sp["scenario_version"]["regex"])
        ids = scenario_ids(path)
        self.assertEqual(len(ids), len(set(ids)), path)
        for f in sp["section_ids"]["fixed_sections"]:
            self.assertIn(f, ids, path)
        for i in ids:
            if i.startswith("A"):
                parent = i.rsplit(".", 1)[0]
                if parent != i:
                    self.assertIn(parent, ids, i)
        return set(ids), m.group(1)

    def test_template(self):
        self.check_scenario(TEMPLATE, approved=False)

    def test_example_plan_references(self):
        ids, version = self.check_scenario(EXAMPLE_SCENARIO, approved=True)
        plan = json.loads(EXAMPLE_PLAN.read_text(encoding="utf-8"))
        self.assertEqual(plan["scenario_version"], version)
        self.assertEqual(plan["approval"]["approved_by"], "user")
        stages = {s["id"]: s for s in self.stages}
        for inst in plan["instances"]:
            self.assertIn(inst["stage"], stages)
            for sid in inst["scenario_ids"]:
                self.assertTrue(sid == "whole" or sid in ids, sid)
            for out in inst.get("outputs", []):
                owners = self.owners_of(out)
                self.assertEqual(len(owners), 1, out)
                self.assertIn(owners[0], stages[inst["stage"]]["outputs"], out)
        for h in plan["handoffs"]:
            s = stages[h["stage"]]
            self.assertEqual(h["from"], s["owner"])
            self.assertIn(h["to_stage"], s["hand_to"])
            self.assertEqual(h["to"], stages[h["to_stage"]]["owner"])
            self.assertEqual(h["scenario_version"], version)
            self.assertTrue(set(h["artifact_ids"]) <= set(s["outputs"]))
            for sid in h["scenario_ids"]:
                self.assertTrue(sid == "whole" or sid in ids, sid)

    def test_rules_wired(self):
        rule = RULE.read_text(encoding="utf-8")
        self.assertIn("Only the human author approves the scenario", rule)
        self.assertIn("scenario-pipeline.yaml", rule)
        self.assertIn("author-scenario.md", PROTOCOL.read_text(encoding="utf-8"))
        self.assertIn("author-scenario.md", (ROOT / ".claude" / "docs" / "coordination-rules.md").read_text(encoding="utf-8"))
        for p in AGENTS_DIR.glob("*.md"):
            t = p.read_text(encoding="utf-8")
            self.assertTrue("team-protocol.md" in t or "author-scenario.md" in t, p.name)


if __name__ == "__main__":
    unittest.main()
