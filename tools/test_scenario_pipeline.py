"""Checks the author-scenario pipeline data (.claude/docs/scenario/scenario-pipeline.yaml)
and its example: one owner per artifact and per path, stage order and inputs, no cycles,
scenario ids, real agents, rule wiring. Stdlib only."""
import hashlib
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / ".claude" / "docs" / "scenario"
DATA = DOC / "scenario-pipeline.yaml"
EXAMPLE_SCENARIO = DOC / "example" / "scenario.example.md"
EXAMPLE_PLAN = DOC / "example" / "plan.example.json"
INCOMPLETE = DOC / "example" / "scenario.incomplete.example.md"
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


def completeness(text, spec, approval):
    """Reference implementation of scenario_completeness: returns the list of failed check ids (empty = complete)."""
    text = text.replace("\r\n", "\n")
    lines = text.split("\n")
    fails = set()
    head = re.compile(spec["heading_regex"])
    field = re.compile(spec["field_regex"])
    blocks, cur = [], None
    for ln in lines:
        m = head.match(ln)
        if m:
            cur = {"id": m.group(2), "body": []}
            blocks.append(cur)
        elif cur is not None:
            cur["body"].append(ln)
    ids = [b["id"] for b in blocks]
    by = {b["id"]: b for b in blocks}

    def has_body(b):
        return any(l.strip() for l in b["body"])

    def fields(b):
        out = {}
        for l in b["body"]:
            m = field.match(l)
            if m:
                out[m.group(1)] = m.group(2).strip()
        return out
    for s in spec["required_fixed_sections"]:
        if ids.count(s) != 1:
            fails.add("SCN-01")
    for s in spec["sections_need_body"]:
        if s not in by or not has_body(by[s]):
            fails.add("SCN-02")
    meta = fields(by["SC-META"]) if "SC-META" in by else {}
    if any(not meta.get(f) for f in spec["meta_required_fields"]) or meta.get("Status") not in spec["meta_status_values"]:
        fails.add("SCN-03")
    acts = [i for i in ids if re.match(r"^A\d{2}$", i)]
    chapters = [i for i in ids if re.match(r"^A\d{2}\.C\d{2}$", i)]
    scenes = [i for i in ids if re.match(r"^A\d{2}\.C\d{2}\.S\d{2}$", i)]
    rs = spec["required_structure"]
    ok = len(acts) >= rs["acts_min"] and all(c.rsplit(".", 1)[0] in acts for c in chapters) and all(s.rsplit(".", 1)[0] in chapters for s in scenes)
    ok = ok and all(sum(1 for c in chapters if c.startswith(a + ".")) >= rs["chapters_per_act_min"] for a in acts)
    ok = ok and all(sum(1 for s in scenes if s.startswith(c + ".")) >= rs["scenes_per_chapter_min"] for c in chapters)
    if not ok:
        fails.add("SCN-04")
    if any(not has_body(by[i]) for i in acts + chapters):
        fails.add("SCN-05")
    live, targets = [], []
    for s in scenes:
        f = fields(by[s])
        if f.get("Status") not in spec["scene_status_values"]:
            fails.add("SCN-06")
            continue
        if f["Status"] == "cut":
            continue
        live.append(s)
        if any(not f.get(k) for k in spec["scene_required_fields"]):
            fails.add("SCN-06")
        targets += [x.strip() for x in f.get("Leads to", "").split(",") if x.strip()]
    endings = []
    if "SC-ENDINGS" in by:
        endings = [m.group(1) for m in (re.match(spec["ending_regex"], l) for l in by["SC-ENDINGS"]["body"]) if m]
    if any(t not in live and t not in endings for t in targets):
        fails.add("SCN-07")
    if len(endings) < rs["endings_min"] or any(e not in targets for e in endings):
        fails.add("SCN-08")
    if any(m in text for m in spec["blocking_markers"] + spec["open_question_markers"]):
        fails.add("SCN-09")
    if re.search(spec["placeholder_regex"], text):
        fails.add("SCN-10")
    m = re.match(spec["version"]["stamp_line_regex"], lines[0])
    if not m or m.group(1) != meta.get("scenario_version"):
        fails.add("SCN-11")
    sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
    if not approval or not m or approval.get("scenario_version") != m.group(1) or approval.get("sha256") != sha \
            or approval.get("approved_by") != spec["approval"]["approved_by"]:
        fails.add("SCN-12")
    return sorted(fails)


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
        self.assertEqual(self.d["agent_access"]["user"]["owns_artifacts"], ["author-scenario", "scenario-approval", "project-truth", "author-signoffs"])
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

    # ---- whole-scenario gate
    def test_gate_on_every_stage_after_author(self):
        gate = self.d["gates"][0]
        self.assertEqual(gate["id"], "gate.whole-scenario")
        self.assertEqual(self.d["scenario_completeness"]["gate"], gate["id"])
        for s in self.stages[1:]:
            self.assertEqual(s["starts_only_after"], gate["id"], s["id"])
        self.assertIsNone(self.stages[0]["starts_only_after"])

    def test_no_input_chain_bypasses_the_approved_scenario(self):
        prod = {o: s for s in self.stages for o in s["outputs"]}
        for s in self.stages[1:]:
            seen, todo = set(), list(s["inputs"])
            while todo:
                a = todo.pop()
                if a in seen:
                    continue
                seen.add(a)
                todo += prod[a]["inputs"]
            self.assertIn("scenario-approval", seen, s["id"])

    def test_completeness_spec_is_data(self):
        c = self.d["scenario_completeness"]
        self.assertEqual(c["required_fixed_sections"][:6], ["SC-META", "SC-PREMISE", "SC-TONE", "SC-CAST", "SC-STRUCTURE", "SC-ENDINGS"])
        self.assertIn("SC-OPEN", c["required_fixed_sections"])
        self.assertIn("- [ ]", c["open_question_markers"])
        self.assertIn("SV-DRAFT", c["blocking_markers"])
        self.assertEqual([x["id"] for x in c["checks"]], ["SCN-%02d" % i for i in range(1, 13)])
        for a in ("acts_min", "chapters_per_act_min", "scenes_per_chapter_min", "endings_min"):
            self.assertGreaterEqual(c["required_structure"][a], 1)

    def test_example_is_complete_and_fixture_and_template_are_not(self):
        c = self.d["scenario_completeness"]
        plan = json.loads(EXAMPLE_PLAN.read_text(encoding="utf-8"))
        self.assertEqual(completeness(EXAMPLE_SCENARIO.read_text(encoding="utf-8"), c, plan["approval"]), [])
        bad = completeness(INCOMPLETE.read_text(encoding="utf-8"), c, None)
        for chk in ("SCN-01", "SCN-02", "SCN-03", "SCN-05", "SCN-06", "SCN-07", "SCN-08", "SCN-09", "SCN-10", "SCN-11", "SCN-12"):
            self.assertIn(chk, bad)
        self.assertTrue(completeness(TEMPLATE.read_text(encoding="utf-8"), c, None))
        good = EXAMPLE_SCENARIO.read_text(encoding="utf-8")
        self.assertIn("SCN-12", completeness(good + "\n", c, plan["approval"]))
        self.assertIn("SCN-09", completeness(good.replace("None.", "- [ ] new question"), c, plan["approval"]))

    # ---- studio structure
    def test_departments(self):
        seen = []
        for d in self.d["departments"]:
            self.assertIn(d["lead"], d["members"], d["id"])
            self.assertEqual(d["approval_chain"][0], d["lead"], d["id"])
            for a in d["members"] + d["approval_chain"]:
                self.assertIn(a, self.agents, d["id"])
            seen += d["members"]
        self.assertEqual(sorted(seen), sorted(self.agents))
        self.assertEqual(len(seen), len(set(seen)))
        self.assertEqual({d["id"] for d in self.d["departments"]},
                         {"direction", "production", "game_design", "narrative", "art", "audio", "engineering", "qa", "release_liveops"})
        for ag, acc in self.d["agent_access"].items():
            if ag != "user":
                self.assertIn(ag, next(d for d in self.d["departments"] if d["id"] == acc["department"])["members"])

    def test_milestones(self):
        ms = self.d["milestones"]
        self.assertEqual([m["id"] for m in ms], ["concept", "pre_production", "vertical_slice", "alpha", "beta", "release_candidate", "gold"])
        where = {}
        for m in ms:
            for sid in m["stages"]:
                self.assertNotIn(sid, where)
                where[sid] = m["order"]
        self.assertEqual(set(where), {s["id"] for s in self.stages})
        orders = [where[s["id"]] for s in self.stages]
        self.assertEqual(orders, sorted(orders))
        for s in self.stages:
            self.assertEqual(ms[where[s["id"]] - 1]["id"], s["milestone"])
        types = set(self.d["criterion_types"])
        ids = []
        for i, m in enumerate(ms):
            self.assertTrue(m["exit_criteria"], m["id"])
            for c in m["exit_criteria"] + m["entry_criteria"]:
                self.assertIn(c["type"], types, c["id"])
                self.assertRegex(c["id"], r"^MS-[A-Z_]+-(EX|EN)-\d{2}$")
                ids.append(c["id"])
                for a in c.get("approval_chain", []):
                    self.assertIn(a, self.agents)
            if i:
                self.assertEqual(m["entry_criteria"][0], dict(m["entry_criteria"][0], type="milestone_exit", milestone=ms[i - 1]["id"]))
            self.assertEqual({c["stage"] for c in m["exit_criteria"] if c["type"] == "stage_done"}, set(m["stages"]))
        self.assertEqual(len(ids), len(set(ids)))
        self.assertIn("scenario_gate", [c["type"] for c in ms[0]["exit_criteria"]])

    def test_rules_wired(self):
        rule = RULE.read_text(encoding="utf-8")
        self.assertIn("Only the human author approves the scenario", rule)
        self.assertIn("scenario-pipeline.yaml", rule)
        self.assertIn("gate.whole-scenario", rule)
        self.assertIn("author-scenario.md", PROTOCOL.read_text(encoding="utf-8"))
        self.assertIn("author-scenario.md", (ROOT / ".claude" / "docs" / "coordination-rules.md").read_text(encoding="utf-8"))
        for p in AGENTS_DIR.glob("*.md"):
            t = p.read_text(encoding="utf-8")
            self.assertTrue("team-protocol.md" in t or "author-scenario.md" in t, p.name)


if __name__ == "__main__":
    unittest.main()
