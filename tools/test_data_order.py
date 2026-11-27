#!/usr/bin/env python3
"""Runtime enforcement of the scenario pipeline (tools/data_order.py) and its wiring: team.py owner|stage|scenario|validate|
handoff --stage, locks.py acquire/guard/guard-bash, step.py begin --stage. Temp sandboxes with a small fixture in the shape
of .claude/docs/scenario/scenario-pipeline.yaml (schema ccgs.scenario-pipeline/1). The static checks of the design file
itself live in tools/test_scenario_pipeline.py (design side); here: conflict simulations at run time.
Usage: python tools/test_data_order.py"""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import data_order as D  # noqa: E402

TEAM = os.path.join(HERE, "team.py")
LOCKS = os.path.join(HERE, "locks.py")
STEP = os.path.join(HERE, "step.py")
AGENTS = ("producer", "creative-director", "narrative-director", "art-director", "game-designer", "level-designer",
          "ai-programmer", "lead-programmer", "writer", "qa-lead", "technical-director")


def art(aid, owner, paths, by=None, exclude=(), kind="design"):
    return {"id": aid, "kind": kind, "paths": list(paths), "exclude": list(exclude), "owner": owner, "readers": "all",
            "proposers": [], "produced_by": by, "samples": []}


def stage(sid, order, owner, inputs, outputs):
    return {"id": sid, "phase": sid.split(".")[0], "owner": owner, "inputs": inputs, "outputs": outputs, "order": order,
            "required": True, "handoff": {"from": owner, "to": [], "carries": outputs}}


PIPELINE = {
    "schema": "ccgs.scenario-pipeline/1",
    "scenario_spec": {"file": "design/scenario/scenario.md", "approval_record": "production/truth/scenario-approval.json", "owner": "user",
                      "section_ids": {"fixed_sections": ["SC-META", "SC-PREMISE", "SC-TONE", "SC-CAST", "SC-STRUCTURE", "SC-ENDINGS", "SC-OPEN"]}},
    "scenario_completeness": {
        "file": "design/scenario/scenario.md", "gate": "gate.whole-scenario",
        "heading_regex": "^(#{2,4}) (SC-[A-Z]+|A\\d{2}(?:\\.C\\d{2}(?:\\.S\\d{2})?)?) [-\\u2014] (.+)$",
        "required_fixed_sections": ["SC-META", "SC-PREMISE", "SC-TONE", "SC-CAST", "SC-STRUCTURE", "SC-ENDINGS", "SC-OPEN"],
        "sections_need_body": ["SC-META", "SC-PREMISE", "SC-TONE", "SC-CAST", "SC-STRUCTURE", "SC-ENDINGS"],
        "meta_required_fields": ["scenario_version", "Game title", "genre_id", "Status"], "meta_status_values": ["complete"],
        "required_structure": {"acts_min": 1, "chapters_per_act_min": 1, "scenes_per_chapter_min": 1, "endings_min": 1},
        "acts_need_body": True, "chapters_need_body": True, "field_regex": "^- ([A-Za-z][A-Za-z0-9_ ]*): (.+)$",
        "scene_required_fields": ["Status", "Summary", "Location", "Characters", "Player does", "Must happen", "Leads to"],
        "scene_status_values": ["planned", "cut"], "cut_scene_required_fields": ["Status"],
        "ending_regex": "^- (E\\d{2}) [-\\u2014] (.+)$",
        "blocking_markers": ["TBD", "TODO", "FIXME", "???", "SV-DRAFT"], "open_question_markers": ["- [ ]", "OPEN:"],
        "placeholder_regex": "\\[[A-Za-z][^\\]\\n]+\\](?!\\()",
        "version": {"stamp_line_regex": "^<!-- scenario_version: (SV-\\d{8}-\\d{2}) -->$", "stamp_line": 1},
    },
    "artifacts": [
        art("author-scenario", "user", ["design/scenario/scenario.md"], "author.scenario", kind="author"),
        art("scenario-approval", "user", ["production/truth/scenario-approval.json"], "author.scenario", kind="author"),
        art("project-truth", "user", ["PROJECT_TRUTH.md", "production/truth/approval.json"], "author.scenario", kind="author"),
        art("agent-workspace", "{agent}", ["production/team/{agent}/**"], kind="workspace"),
        art("game-concept", "creative-director", ["design/gdd/game-concept.md"], "concept.game-concept"),
        art("scene-breakdown", "narrative-director", ["design/narrative/scene-breakdown.md"], "concept.narrative-canon"),
        art("art-bible", "art-director", ["design/art/**"], "concept.art-bible"),
        art("system-gdds", "game-designer", ["design/gdd/*.md"], "systems-design.design-system", exclude=["design/gdd/game-concept.md"]),
        art("level-designs", "level-designer", ["design/levels/*.md"], "systems-design.level-design"),
        art("content-maps", "level-designer", ["Content/Maps/**"], "production.content", kind="technical"),
        art("code-ai", "ai-programmer", ["Source/*/AI/**"], "production.implement", kind="technical"),
        art("code-other", "lead-programmer", ["Source/**"], "production.implement", exclude=["Source/*/AI/**"], kind="technical"),
    ],
    "stages": [
        stage("author.scenario", 1, "user", [], ["author-scenario", "scenario-approval", "project-truth"]),
        stage("concept.game-concept", 2, "creative-director", ["author-scenario", "scenario-approval", "project-truth"], ["game-concept"]),
        stage("concept.narrative-canon", 3, "narrative-director", ["author-scenario", "game-concept"], ["scene-breakdown"]),
        stage("concept.art-bible", 4, "art-director", ["game-concept", "scene-breakdown"], ["art-bible"]),
        stage("systems-design.design-system", 5, "game-designer", ["game-concept", "scene-breakdown"], ["system-gdds"]),
        stage("systems-design.level-design", 6, "level-designer", ["scene-breakdown", "system-gdds", "art-bible"], ["level-designs"]),
        stage("production.implement", 7, "lead-programmer", ["system-gdds"], ["code-ai", "code-other"]),
        stage("production.content", 8, "level-designer", ["level-designs", "art-bible"], ["content-maps"]),
    ],
}
def scene(sid, title, leads, extra=""):
    return ("#### %s - %s\n- Status: planned\n- Summary: %s happens.\n- Location: harbour\n- Characters: hero\n"
            "- Player does: explore\n- Must happen: a choice\n- Leads to: %s\n%s" % (sid, title, title.lower(), leads, extra))


SCENARIO = ("""<!-- scenario_version: SV-DRAFT -->
# Author scenario: Test

## SC-META - Metadata
- scenario_version: SV-DRAFT
- Game title: Test
- genre_id: action_adventure
- Status: complete
## SC-PREMISE - Premise
A test premise.
## SC-TONE - Tone and themes
Dry.
## SC-CAST - Cast
- hero: lead
## SC-STRUCTURE - Structure
One act, two chapters.
## SC-ENDINGS - Endings
- E01 - The hero leaves the harbour.
## SC-OPEN - Open questions of the author
None.

## A01 - Act
Act goal.
### A01.C01 - Chapter
Chapter goal.
""" + scene("A01.C01.S01", "Opening", "A01.C01.S02") + scene("A01.C01.S02", "Fight", "A01.C02.S01") + """### A01.C02 - Second
Chapter goal.
""" + scene("A01.C02.S01", "Turn", "E01"))


def py(script, *args, stdin=None, env=None, root=None):
    e = dict(os.environ)
    for k in list(e):
        if k.startswith("CCGS_"):
            e.pop(k)
    e.update(env or {})
    argv = [sys.executable, script] + (["--root", root] if root else []) + list(args)
    p = subprocess.run(argv, capture_output=True, env=e, input=stdin.encode("utf-8") if isinstance(stdin, str) else stdin)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def write(fp, text):
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    with open(fp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def read(fp):
    with open(fp, encoding="utf-8") as f:
        return f.read()


class Sandbox(unittest.TestCase):
    pipeline = PIPELINE

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="data order ")
        self.root = self.tmp.name
        h = {"version": 1, "agents": {}}
        for n in AGENTS:
            write(self.p(".claude", "agents", n + ".md"), "---\nname: %s\ndescription: test\n---\n" % n)
            top = n == "producer"
            h["agents"][n] = {"tier": 1 if top else 2, "reports_to": ["user"] if top else ["producer"],
                              "reviewer": "user" if top else "producer", "peer_reviewer": "technical-director" if top else "qa-lead",
                              "owns": [], "skills": []}
        h["agents"]["qa-lead"]["peer_reviewer"] = "technical-director"
        write(self.p("production", "team", "hierarchy.json"), json.dumps(h))
        for d in ("handoffs", "gaps", "journal", "locks"):
            os.makedirs(self.p("production", d), exist_ok=True)
        write(self.p("PROJECT_TRUTH.md"), "# PROJECT_TRUTH\n")
        if self.pipeline is not None:
            write(self.p(".claude", "docs", "scenario", "scenario-pipeline.yaml"),
                  "# fixture in the shape of scenario-pipeline.yaml\n" + json.dumps(self.pipeline, indent=1))
        write(self.p("design", "scenario", "scenario.md"), SCENARIO)

    def tearDown(self):
        self.tmp.cleanup()

    def p(self, *parts):
        return os.path.join(self.root, *parts)

    def team(self, *args, **kw):
        return py(TEAM, *args, root=self.root, **kw)

    def approve_all(self):
        self.assertEqual(self.team("truth", "approve", "--by", "user")[0], 0)
        rc, out, err = self.team("scenario", "approve", "--by", "user")
        self.assertEqual(rc, 0, err)
        return re.search(r"SV-\d{8}-\d{2}", out).group(0)

    def guard(self, agent, path, tool="Write"):
        payload = {"tool_name": tool, "agent_type": agent, "tool_input": {"file_path": os.path.join(self.root, path), "content": "x"},
                   "cwd": self.root}
        return py(LOCKS, "guard", stdin=json.dumps(payload), root=self.root)

    def guard_bash(self, agent, cmd):
        payload = {"tool_name": "Bash", "agent_type": agent, "tool_input": {"command": cmd}, "cwd": self.root}
        return py(LOCKS, "guard-bash", stdin=json.dumps(payload), root=self.root)

    def deliver(self, stage_id, sender, receiver, output, ids=None, artifacts=None, status="done"):
        write(self.p(*output.split("/")), "# %s\n" % output)
        args = ["handoff", "new", "--from", sender, "--to", receiver, "--stage", stage_id, "--slug", stage_id.replace(".", "-"),
                "--goal", "deliver %s" % stage_id, "--inputs", "design/scenario/scenario.md", "--outputs", output,
                "--done-when", "`%s` exists" % output, "--out-of-scope", "none", "--hand-to", receiver, "--budget", "2"]
        if ids:
            args += ["--scenario-ids", ids]
        if artifacts:
            args += ["--artifacts", artifacts]
        rc, out, err = self.team(*args)
        self.assertEqual(rc, 0, err)
        hid = re.search(r"production/handoffs/(HO-[^ ]+)\.md", out).group(1)
        if status:
            rc, out, err = self.team("handoff", "set", hid, status, "--by", receiver)
            self.assertEqual(rc, 0, err)
        return hid

    def deliver_concept(self):
        self.deliver("concept.game-concept", "creative-director", "narrative-director", "design/gdd/game-concept.md")
        self.deliver("concept.narrative-canon", "narrative-director", "game-designer", "design/narrative/scene-breakdown.md",
                     ids="A01")


class PatternTests(unittest.TestCase):
    def test_globs(self):
        self.assertTrue(D.glob_match("Source/**", "Source/Game/A.cpp"))
        self.assertTrue(D.glob_match("Source/*/AI/**", "Source/Game/AI/Brain.cpp"))
        self.assertFalse(D.glob_match("Source/*/AI/**", "Source/Game/Core/A.cpp"))
        self.assertTrue(D.glob_match("design/gdd/*.md", "design/gdd/combat.md"))
        self.assertFalse(D.glob_match("design/gdd/*.md", "design/gdd/sub/combat.md"))
        self.assertTrue(D.glob_match("design/GDD/*.md", "design/gdd/a.md"))  # Windows: one file, two spellings
        self.assertTrue(D.glob_match("design/gdd/", "design/gdd/x/y.md"))  # hierarchy.json 'dir/' style
        cap = []
        self.assertTrue(D.glob_match("production/team/{agent}/**", "production/team/writer/notes.md", cap))
        self.assertEqual(cap, ["writer"])
        self.assertFalse(D.glob_match("production/team/{agent}/**", "production/team/hierarchy.json"))

    def test_same_semantics_as_the_design_reference(self):
        try:
            import test_scenario_pipeline as REF
        except Exception as e:  # noqa: BLE001 - the design-side test may be absent from a trimmed kit
            self.skipTest("tools/test_scenario_pipeline.py not importable: %s" % e)
        agents = ["writer", "game-designer"]
        pats = ["Source/**", "Source/*/AI/**", "design/gdd/*.md", "production/team/{agent}/**", "**/x.md", "a/**/b.md",
                "production/team/{agent}/proposals/scenario/SP-*.md", "Content/Maps/**"]
        paths = ["Source/Game/A.cpp", "Source/Game/AI/B.cpp", "design/gdd/a.md", "design/gdd/s/a.md", "production/team/writer/n.md",
                 "production/team/hierarchy.json", "x.md", "d/x.md", "a/b.md", "a/c/d/b.md", "Content/Maps", "Content/Maps/L.umap",
                 "production/team/game-designer/proposals/scenario/SP-0001-x.md", "production/team/nobody/n.md"]
        for p in pats:
            for r in paths:
                self.assertEqual(bool(REF.glob_regex(p, agents).match(r)), D.glob_match(p, r, agents=agents), (p, r))

    def test_ids_touch(self):
        self.assertTrue(D.ids_touch(["A01"], ["A01.C02.S03"]))
        self.assertTrue(D.ids_touch(["A01.C02.S03"], ["A01.C02"]))
        self.assertTrue(D.ids_touch(["whole"], ["A02"]))
        self.assertFalse(D.ids_touch(["A01.C01"], ["A01.C02"]))
        self.assertFalse(D.ids_touch(["A01"], ["A010"]))

    def test_stamp_formats_round_trip(self):
        with tempfile.TemporaryDirectory() as d:
            for name, body in (("a.md", "# Doc\n"), ("b.md", "<!-- scenario_version: SV-20260101-01 -->\n# Doc\n"),
                               ("c.json", "{\"k\": 1}"), ("d.yaml", "k: v\n"), ("e.uasset", "\x00bin")):
                fp = os.path.join(d, name)
                write(fp, body)
                D.apply_stamp(fp, "SV-20261127-02", ["A01.C01"])
                got = D.read_stamp(fp)
                self.assertEqual(got, {"version": "SV-20261127-02", "ids": ["A01.C01"]}, name)
                D.apply_stamp(fp, "SV-20261127-03")
                self.assertEqual(D.read_stamp(fp)["version"], "SV-20261127-03", name)
            self.assertEqual(read(os.path.join(d, "b.md")).count("scenario_version"), 1)
            self.assertTrue(read(os.path.join(d, "a.md")).startswith("<!-- scenario_version: SV-20261127-03 -->"))
            self.assertTrue(os.path.isfile(os.path.join(d, "e.uasset.scenario.json")))
            self.assertRaises(ValueError, D.apply_stamp, os.path.join(d, "a.md"), "v3")


class LoaderTests(Sandbox):
    def test_fixture_loads_from_the_design_path(self):
        pipe = D.load_pipeline(self.root)
        self.assertEqual(pipe["source"], ".claude/docs/scenario/scenario-pipeline.yaml")
        self.assertEqual(pipe["errors"], [])
        self.assertEqual(D.owner_of(pipe, "design/gdd/combat.md")[0], "game-designer")
        self.assertEqual(D.owner_of(pipe, "design/gdd/game-concept.md")[0], "creative-director")  # exclude honoured
        self.assertEqual(D.owner_of(pipe, "Source/Game/AI/Brain.cpp")[0], "ai-programmer")
        self.assertEqual(D.owner_of(pipe, "Source/Game/Core/A.cpp")[0], "lead-programmer")
        self.assertEqual(D.owner_of(pipe, "production/team/writer/notes.md")[0], "writer")
        self.assertEqual(D.stage_of(pipe, "design/levels/map01.md")["id"], "systems-design.level-design")
        self.assertIn("level-designer", D.readers_of(pipe, "design/art/style.md"))
        self.assertEqual(D.validate(self.root), ([], []))

    def test_the_real_design_file_loads(self):
        real = os.path.join(KIT, ".claude", "docs", "scenario", "scenario-pipeline.yaml")
        if not os.path.isfile(real):
            self.skipTest("design file not in this checkout")
        os.environ["CCGS_PIPELINE_FILE"] = real
        try:
            pipe = D.load_pipeline(self.root)
        finally:
            del os.environ["CCGS_PIPELINE_FILE"]
        self.assertEqual(pipe["errors"], [])
        self.assertGreater(len(pipe["stages"]), 5)
        self.assertEqual(D.owner_of(pipe, "design/scenario/scenario.md")[0], "user")
        self.assertEqual(pipe["stages"][0]["owner"], "user")

    def test_simple_shape_still_loads(self):
        doc = {"stages": [{"id": "s1", "owner": "game-designer", "outputs": ["design/gdd/"]}],
               "ownership": [{"path": "Source/", "owner": "lead-programmer"}]}
        write(self.p(".claude", "docs", "scenario", "scenario-pipeline.yaml"), json.dumps(doc))
        pipe = D.load_pipeline(self.root)
        self.assertEqual(D.owner_of(pipe, "design/gdd/a.md")[0], "game-designer")
        self.assertEqual(D.owner_of(pipe, "Source/x.cpp")[0], "lead-programmer")

    def test_unreadable_design_file_fails_closed(self):
        write(self.p(".claude", "docs", "scenario", "scenario-pipeline.yaml"), "# x\n{not json")
        rc, out, err = self.team("validate")
        self.assertEqual(rc, 1)
        self.assertIn("data order", out)
        rc, out, err = self.guard("game-designer", "design/gdd/a.md")
        self.assertEqual(rc, 2)
        self.assertIn("pipeline-unreadable", err)


class LegacyTests(Sandbox):
    pipeline = None

    def test_without_design_file_owns_are_advisory(self):
        h = json.loads(read(self.p("production", "team", "hierarchy.json")))
        h["agents"]["writer"]["owns"] = ["design/narrative/"]
        h["agents"]["creative-director"]["owns"] = ["design/narrative/"]
        write(self.p("production", "team", "hierarchy.json"), json.dumps(h))
        err, warn = D.validate(self.root)
        self.assertEqual(err, [])
        self.assertTrue(any("design/narrative/**" in w and "legacy" in w for w in warn), warn)
        self.assertEqual(D.decide_write(self.root, "game-designer", "design/narrative/a.md")["verdict"], "warn")
        self.assertEqual(self.guard("game-designer", "design/narrative/a.md")[0], 0)
        self.assertEqual(D.stage_mode(D.load_pipeline(self.root)), "off")


class MissingModuleTests(Sandbox):
    """A kit copied without tools/data_order.py (older copy lists): no pipeline file => tools work as before;
    pipeline file present => identified writes are refused (fail closed)."""

    def test_kit_without_data_order(self):
        import shutil
        kit = os.path.join(self.root, "tools")
        os.makedirs(kit, exist_ok=True)
        for f in ("team.py", "locks.py", "step.py", "boundaries.py", "governance.py", "memory_levels.py", "toolchain.py", "gate_precheck.py"):
            if os.path.isfile(os.path.join(HERE, f)):
                shutil.copy(os.path.join(HERE, f), kit)
        pf = self.p(".claude", "docs", "scenario", "scenario-pipeline.yaml")
        body = read(pf)
        os.remove(pf)
        payload = json.dumps({"tool_name": "Write", "agent_type": "writer", "tool_input": {"file_path": self.p("design", "gdd", "x.md")}, "cwd": self.root})
        rc, out, err = py(os.path.join(kit, "locks.py"), "guard", stdin=payload, root=self.root)
        self.assertEqual(rc, 0, err)
        rc, out, err = py(os.path.join(kit, "team.py"), "owner", "hook", stdin="{}", root=self.root)
        self.assertEqual(rc, 0, err)
        write(pf, body)
        rc, out, err = py(os.path.join(kit, "locks.py"), "guard", stdin=payload, root=self.root)
        self.assertEqual(rc, 2)
        self.assertIn("data_order.py is missing", err)
        rc, out, err = py(os.path.join(kit, "team.py"), "validate", root=self.root)
        self.assertIn("data_order.py is missing", out + err)


class OwnershipTests(Sandbox):
    def test_conflict_two_agents_one_file(self):
        doc = json.loads(json.dumps(PIPELINE))
        doc["artifacts"].append(art("gdd-notes", "writer", ["design/gdd/*.md"], None))
        write(self.p(".claude", "docs", "scenario", "scenario-pipeline.yaml"), json.dumps(doc))
        write(self.p("design", "gdd", "combat.md"), "# combat\n")
        rc, out, err = self.team("validate")
        self.assertEqual(rc, 1, out)
        self.assertIn("design/gdd/combat.md matches 2 artifacts (gdd-notes, system-gdds)", out)
        self.approve_all()
        for agent in ("writer", "game-designer"):
            rc, out, err = self.guard(agent, "design/gdd/combat.md")
            self.assertEqual(rc, 2, (agent, err))
            self.assertIn("ownership-conflict", err)
        rc, out, err = py(LOCKS, "acquire", "design/gdd/combat.md", "--owner", "writer", "--task", "t1", root=self.root)
        self.assertEqual(rc, 1)
        self.assertEqual([f for f in os.listdir(self.p("production", "locks")) if f.endswith(".lock")], [])

    def test_unowned_path(self):
        write(self.p("Content", "Characters", "Hero.uasset"), "x")
        write(self.p("design", "CLAUDE.md"), "kit file")
        err, _w = D.validate(self.root)
        self.assertTrue(any("Content/Characters/ have no owner" in e for e in err), err)
        self.assertFalse(any("CLAUDE.md" in e for e in err), err)
        rc, out, err = self.guard("level-designer", "Content/Characters/Hero.uasset")
        self.assertEqual(rc, 2)
        self.assertIn("unowned-path", err)

    def test_write_outside_owned_paths(self):
        rc, out, err = self.guard("lead-programmer", "Source/Game/AI/Brain.cpp")
        self.assertEqual(rc, 2)
        self.assertIn("belongs to ai-programmer", err)
        rc, out, err = py(LOCKS, "acquire", "design/art/style.md", "--owner", "game-designer", "--task", "t1", root=self.root)
        self.assertEqual(rc, 1)
        self.assertIn("not-owner", err)
        rc, out, err = self.guard_bash("game-designer", "echo x > design/art/style.md")
        self.assertEqual(rc, 2)
        self.assertIn("not-owner", err)
        self.assertEqual(self.guard_bash("game-designer", "echo x > notes.txt")[0], 0)  # not game data
        self.assertEqual(self.guard("writer", "production/team/writer/notes.md")[0], 0)  # own workspace
        self.assertEqual(self.team("owner", "check", "writer", "design/gdd/a.md")[0], 1)

    def test_agents_never_write_the_scenario_or_its_approval(self):
        for path in ("design/scenario/scenario.md", "production/truth/scenario-approval.json"):
            for agent in ("creative-director", "producer", "narrative-director"):
                rc, out, err = self.guard(agent, path)
                self.assertEqual(rc, 2, (agent, path, err))
                self.assertTrue("scenario-author-only" in err or "truth-directorate-only" in err, err)
        rc, out, err = self.guard("narrative-director", "design/scenario/notes-from-agent.md")
        self.assertEqual(rc, 2)
        self.assertIn("scenario-author-only", err)
        rc, out, err = py(LOCKS, "acquire", "design/scenario/", "--owner", "creative-director", "--task", "t", root=self.root)
        self.assertEqual(rc, 1)
        payload = {"tool_name": "Write", "tool_input": {"file_path": self.p("design", "scenario", "scenario.md")}}
        self.assertEqual(py(LOCKS, "guard", stdin=json.dumps(payload), root=self.root)[0], 0)  # the author's own editor

    def test_yaml_wins_over_hierarchy_owns(self):
        h = json.loads(read(self.p("production", "team", "hierarchy.json")))
        h["agents"]["writer"]["owns"] = ["design/gdd/"]
        write(self.p("production", "team", "hierarchy.json"), json.dumps(h))
        err, warn = D.validate(self.root)
        self.assertEqual(err, [])
        self.assertTrue(any("writer owns design/gdd/**" in w and "game-designer" in w for w in warn), warn)
        self.assertEqual(self.guard("writer", "design/gdd/combat.md")[0], 2)
        rc, out, err = self.team("owner", "reconcile")
        self.assertIn("1 hierarchy 'owns' entry disagree", out)
        sys.path.insert(0, HERE)
        import locks as LK
        self.assertEqual(LK.hierarchy_owner(self.root, "design/gdd/combat.md"), "game-designer")

    def test_modes(self):
        self.assertEqual(self.guard("writer", "design/art/x.md")[0], 2)
        payload = json.dumps({"tool_name": "Write", "agent_type": "writer", "tool_input": {"file_path": self.p("design", "art", "x.md")}})
        rc, out, err = py(LOCKS, "guard", root=self.root, env={"CCGS_OWNERSHIP_MODE": "off"}, stdin=payload)
        self.assertEqual(rc, 2)  # the ownership switch never opens game data before the scenario is approved
        self.assertIn("scenario-first", err)
        self.approve_all()
        self.assertEqual(py(LOCKS, "guard", root=self.root, env={"CCGS_OWNERSHIP_MODE": "warn"}, stdin=payload)[0], 0)

    def test_owner_cli_and_hook(self):
        rc, out, err = self.team("owner", "who", "Source/Game/AI/Brain.cpp")
        self.assertEqual(rc, 0)
        self.assertIn("owner=ai-programmer artifact=code-ai stage=production.implement", out)
        rc, out, err = self.team("owner", "brief", "game-designer")
        self.assertIn("You write only:", out)
        self.assertIn("design/gdd/*.md", out)
        self.assertIn("production/team/game-designer/**", out)
        self.assertIn("Stage systems-design.design-system: closed", out)
        rc, out, err = self.team("owner", "hook", stdin=json.dumps({"hook_event_name": "SubagentStart", "agent_type": "art-director"}))
        self.assertEqual(rc, 0)
        self.assertIn("design/art/**", json.loads(out)["hookSpecificOutput"]["additionalContext"])
        self.assertEqual(self.team("owner", "hook", stdin="garbage")[0], 0)
        self.assertEqual(self.team("owner", "hook", stdin=json.dumps({"agent_type": "../x"}))[0], 0)


class ScenarioTests(Sandbox):
    def test_only_the_author_approves(self):
        for who in ("creative-director", "producer", "nobody"):
            rc, out, err = self.team("scenario", "approve", "--by", who)
            self.assertEqual(rc, 1, who)
            self.assertIn("only the game author", err)
        self.assertFalse(os.path.exists(self.p("production", "truth", "scenario-approval.json")))
        v1 = self.approve_all()
        rec = json.loads(read(self.p("production", "truth", "scenario-approval.json")))
        self.assertEqual(rec["scenario_version"], v1)
        self.assertEqual(rec["approved_by"], "user")
        self.assertIsNone(rec["previous"])
        self.assertRegex(rec["approved_at"], r"\+00:00$")
        rc, out, err = self.team("scenario", "approve", "--by", "user")
        self.assertIn("unchanged", out)
        with open(self.p("design", "scenario", "scenario.md"), "a", encoding="utf-8", newline="\r\n") as f:
            f.write(scene("A01.C02.S02", "New scene", "E01"))  # a CRLF edit on top of an LF file must still stamp
        self.assertEqual(self.team("scenario", "approve", "--by", "user")[0], 2)  # must name changed ids
        rc, out, err = self.team("scenario", "approve", "--by", "user", "--changed-ids", "A01.C02", "--proposals", "SP-0001")
        self.assertEqual(rc, 0, err)
        rec = json.loads(read(self.p("production", "truth", "scenario-approval.json")))
        self.assertEqual(rec["previous"], v1)
        self.assertEqual(rec["changed_ids"], ["A01.C02"])
        self.assertEqual(int(rec["scenario_version"][-2:]), int(v1[-2:]) + 1)

    def test_author_that_is_an_agent_is_rejected(self):
        doc = json.loads(json.dumps(PIPELINE))
        doc["scenario_spec"]["owner"] = "producer"
        write(self.p(".claude", "docs", "scenario", "scenario-pipeline.yaml"), json.dumps(doc))
        self.assertEqual(self.team("scenario", "approve", "--by", "producer")[0], 1)
        self.assertTrue(any("is an agent" in e for e in D.validate(self.root)[0]))

    def test_hand_edited_approval_by_an_agent_is_invalid(self):
        self.approve_all()
        rec = json.loads(read(self.p("production", "truth", "scenario-approval.json")))
        rec["approved_by"] = "creative-director"
        write(self.p("production", "truth", "scenario-approval.json"), json.dumps(rec))
        self.assertEqual(D.scenario_status(self.root)["problem"], "scenario_approval_invalid")


class StageTests(Sandbox):
    def test_gate_needs_the_scenario_and_truth(self):
        ok, probs = D.stage_gate(self.root, "concept.game-concept", "creative-director")
        self.assertFalse(ok)
        self.assertEqual({p["reason"] for p in probs}, {"scenario_not_approved", "truth_not_approved"})
        self.approve_all()
        self.assertEqual(D.stage_gate(self.root, "concept.game-concept", "creative-director"), (True, []))
        self.assertEqual(D.stage_gate(self.root, "concept.game-concept", "writer")[1][0]["reason"], "stage_owner")

    def test_stage_before_its_input_is_blocked_everywhere(self):
        self.approve_all()
        rc, out, err = py(STEP, "--json", "begin", "lvl", "--agent", "level-designer", "--step", "map 01",
                          "--stage", "systems-design.level-design", root=self.root)
        self.assertEqual(rc, 1, out + err)
        doc = json.loads(out)
        self.assertEqual(doc["data"]["reason"], "stage_handoff_missing")
        rc, out, err = py(STEP, "--json", "begin", "lvl", "--agent", "level-designer", "--step", "map 01",
                          "--paths", "design/levels/map01.md", root=self.root)
        self.assertEqual(json.loads(out)["data"]["stage"], "systems-design.level-design")
        rc, out, err = self.guard("level-designer", "design/levels/map01.md")
        self.assertEqual(rc, 2)
        self.assertIn("stage-gate", err)
        self.assertEqual(self.team("stage", "check", "systems-design.level-design", "--agent", "level-designer")[0], 1)
        self.assertFalse(os.path.exists(self.p("production", "checkpoints", "lvl.json")))
        self.assertEqual(py(STEP, "begin", "x", "--agent", "level-designer", "--step", "s", "--stage", "nope", root=self.root)[0], 2)
        rc, out, err = py(STEP, "begin", "x", "--agent", "writer", "--step", "s", "--stage", "concept.game-concept", root=self.root)
        self.assertEqual(rc, 1)
        self.assertIn("stage_owner", out + err)

    def test_in_order_flow(self):
        self.approve_all()
        self.assertEqual(py(STEP, "begin", "concept", "--agent", "creative-director", "--step", "concept",
                            "--stage", "concept.game-concept", root=self.root)[0], 0)
        self.assertEqual(self.guard("creative-director", "design/gdd/game-concept.md")[0], 0)
        self.assertEqual(D.stage_gate(self.root, "concept.narrative-canon")[1][0]["reason"], "handoff_missing")
        hid = self.deliver("concept.game-concept", "creative-director", "narrative-director", "design/gdd/game-concept.md", status=None)
        self.assertEqual(D.stage_gate(self.root, "concept.narrative-canon")[1][0]["reason"], "handoff_not_done")
        self.assertEqual(self.team("handoff", "set", hid, "done", "--by", "narrative-director")[0], 0)
        self.assertEqual(D.stage_gate(self.root, "concept.narrative-canon", "narrative-director"), (True, []))
        card = read(self.p("production", "handoffs", hid + ".md"))
        self.assertIn("Stage / Etap: concept.game-concept", card)
        self.assertIn("Artifacts / Artefakty: game-concept", card)
        self.deliver("concept.narrative-canon", "narrative-director", "game-designer", "design/narrative/scene-breakdown.md", ids="A01")
        self.assertTrue(D.stage_gate(self.root, "systems-design.design-system", "game-designer")[0])
        self.assertEqual(D.stage_gate(self.root, "systems-design.level-design")[1][0]["reason"], "handoff_missing")
        self.deliver("systems-design.design-system", "game-designer", "level-designer", "design/gdd/combat.md")
        self.deliver("concept.art-bible", "art-director", "level-designer", "design/art/bible.md")
        self.assertEqual(D.stage_gate(self.root, "systems-design.level-design", "level-designer"), (True, []))
        self.assertEqual(self.guard("level-designer", "design/levels/map01.md")[0], 0)
        rc, out, err = self.team("stage", "list")
        self.assertIn("systems-design.level-design", out)

    def test_handoff_refusals(self):
        self.approve_all()
        base = ["handoff", "new", "--to", "narrative-director", "--goal", "g", "--inputs", "design/scenario/scenario.md",
                "--outputs", "design/gdd/game-concept.md", "--done-when", "`design/gdd/game-concept.md` exists", "--out-of-scope", "none",
                "--hand-to", "narrative-director", "--budget", "2"]
        rc, out, err = self.team(*(base + ["--from", "writer", "--stage", "concept.game-concept"]))
        self.assertEqual(rc, 2)
        self.assertIn("owns neither", err)
        rc, out, err = self.team(*(base + ["--from", "creative-director", "--stage", "concept.game-concept", "--artifacts", "art-bible"]))
        self.assertEqual(rc, 2)
        self.assertIn("not an output", err)
        rc, out, err = self.team(*(base + ["--from", "creative-director", "--stage", "nope"]))
        self.assertEqual(rc, 2)

    def test_stale_scenario_only_for_changed_ids(self):
        v1 = self.approve_all()
        self.deliver_concept()
        write(self.p("design", "gdd", "combat.md"), "# Combat\n")
        write(self.p("design", "gdd", "economy.md"), "# Economy\n")
        self.assertEqual(self.team("scenario", "stamp", "design/gdd/combat.md", "--ids", "A01.C01")[0], 0)
        self.assertEqual(self.team("scenario", "stamp", "design/gdd/economy.md", "--ids", "A01.C02")[0], 0)
        self.assertEqual(self.team("scenario", "stale")[0], 0)
        # the author edits the scenario: work stops until the author approves the new text
        with open(self.p("design", "scenario", "scenario.md"), "a", encoding="utf-8") as f:
            f.write(scene("A01.C01.S03", "New ending of the chapter", "E01"))
        self.assertEqual(D.stage_gate(self.root, "systems-design.design-system")[1][0]["reason"], "scenario_changed")
        self.assertEqual(self.guard("game-designer", "design/gdd/combat.md")[0], 2)
        rc, out, err = self.team("scenario", "approve", "--by", "user", "--changed-ids", "A01.C01")
        self.assertEqual(rc, 0, err)
        self.assertIn("STALE for game-designer: design/gdd/combat.md", out)
        self.assertNotIn("economy.md", out)  # A01.C02 is untouched: still valid
        self.assertIn("STALE for narrative-director", out)  # its handoff covered A01
        self.assertTrue(any("scenario-sv" in f.lower() for f in os.listdir(self.p("production", "team", "game-designer", "inbox"))))
        rc, out, err = self.team("scenario", "stale")
        self.assertEqual(rc, 1)
        self.assertIn("design/gdd/combat.md", out)
        reasons = [p["reason"] for p in D.stage_gate(self.root, "systems-design.design-system")[1]]
        self.assertEqual(set(reasons), {"handoff_stale"})  # both input handoffs (game-concept 'whole', scene-breakdown A01)
        # re-check and hand off again against the new version
        self.deliver("concept.game-concept", "creative-director", "narrative-director", "design/gdd/game-concept.md")
        self.deliver("concept.narrative-canon", "narrative-director", "game-designer", "design/narrative/scene-breakdown.md", ids="A01")
        self.assertTrue(D.stage_gate(self.root, "systems-design.design-system")[0])
        self.assertEqual(self.team("scenario", "stamp", "design/gdd/combat.md", "--ids", "A01.C01")[0], 0)
        self.assertEqual(self.team("scenario", "stale")[0], 0)
        self.assertNotEqual(v1, D.scenario_status(self.root)["version"])

    def test_old_handoff_cannot_be_marked_done_after_a_change(self):
        self.approve_all()
        hid = self.deliver("concept.game-concept", "creative-director", "narrative-director", "design/gdd/game-concept.md", status=None)
        with open(self.p("design", "scenario", "scenario.md"), "a", encoding="utf-8") as f:
            f.write("x\n")
        self.assertEqual(self.team("scenario", "approve", "--by", "user", "--changed-ids", "whole")[0], 0)
        rc, out, err = self.team("handoff", "set", hid, "done", "--by", "narrative-director")
        self.assertEqual(rc, 2)
        self.assertIn("made against scenario", err)

    def test_banner_and_no_stage_switch(self):
        rc, out, err = self.team("brief")
        self.assertIn("Data order: .claude/docs/scenario/scenario-pipeline.yaml (enforce)", out)
        self.approve_all()
        rc, out, err = py(STEP, "begin", "lvl", "--agent", "level-designer", "--step", "x", "--stage", "systems-design.level-design",
                          root=self.root, env={"CCGS_STAGE_MODE": "off"})
        self.assertEqual(rc, 1, out + err)  # the old switch is gone: an agent cannot open a stage out of order
        self.assertIn("CLOSED", out + err)


def scenario_variant(text, old, new):
    assert old in text, old
    return text.replace(old, new)


class CompletenessTests(Sandbox):
    """The whole scenario or nothing (scenario_completeness, SCN-01..SCN-12 of the design file)."""

    def set_scenario(self, text):
        write(self.p("design", "scenario", "scenario.md"), text)

    def codes(self, ignore_version=True):
        return [x["code"] for x in D.scenario_completeness(self.root, ignore_version=ignore_version)["problems"]]

    def test_fixture_is_complete_and_template_is_not(self):
        self.assertEqual(self.codes(), [])
        self.assertEqual(sorted(set(self.codes(ignore_version=False))), ["SCN-09", "SCN-11"])  # SV-DRAFT: not approvable as is
        tpl = os.path.join(KIT, ".claude", "docs", "templates", "author-scenario.md")
        if os.path.isfile(tpl):
            self.set_scenario(read(tpl))
            self.assertTrue({"SCN-03", "SCN-10"} <= set(self.codes()), self.codes())

    def test_each_check_names_its_failure(self):
        cases = [
            (("## SC-ENDINGS - Endings\n- E01 - The hero leaves the harbour.\n", ""), "SCN-01"),
            (("## SC-PREMISE - Premise\nA test premise.\n", "## SC-PREMISE - Premise\n\n"), "SCN-02"),
            (("- Status: complete", "- Status: draft"), "SCN-03"),
            (("- genre_id: action_adventure\n", ""), "SCN-03"),
            (("### A01.C02 - Second\nChapter goal.\n", "### A01.C02 - Second\nChapter goal.\n### A01.C03 - Empty\nNothing yet.\n"), "SCN-04"),
            (("## A01 - Act\nAct goal.\n", "## A01 - Act\n"), "SCN-05"),
            (("- Location: harbour\n", ""), "SCN-06"),
            (("- Leads to: A01.C02.S01", "- Leads to: A01.C09.S01"), "SCN-07"),
            (("- Leads to: E01", "- Leads to: A01.C01.S01"), "SCN-08"),
            (("None.\n", "- [ ] Who betrays the hero?\n"), "SCN-09"),
            (("Dry.", "Dry. TODO: more"), "SCN-09"),
            (("A test premise.", "[One paragraph: who, where, what is at stake.]"), "SCN-10"),
        ]
        for (old, new), code in cases:
            self.set_scenario(scenario_variant(SCENARIO, old, new))
            self.assertIn(code, self.codes(), (old, new))
        self.set_scenario(SCENARIO.replace("<!-- scenario_version: SV-DRAFT -->\n", ""))
        self.assertIn("SCN-11", self.codes(ignore_version=False))
        self.set_scenario(SCENARIO)
        self.assertEqual(self.codes(), [])

    def test_same_verdicts_as_the_design_reference(self):
        try:
            import test_scenario_pipeline as REF
            ref = REF.completeness
        except Exception as e:  # noqa: BLE001 - the design-side test may be absent or older
            self.skipTest("design-side completeness() not importable: %s" % e)
        spec = PIPELINE["scenario_completeness"]
        texts = [SCENARIO, SCENARIO.replace("SV-DRAFT", "SV-20261127-01")]
        for f in ("scenario.example.md", "scenario.incomplete.example.md"):
            fp = os.path.join(KIT, ".claude", "docs", "scenario", "example", f)
            if os.path.isfile(fp):
                texts.append(read(fp))
        tpl = os.path.join(KIT, ".claude", "docs", "templates", "author-scenario.md")
        if os.path.isfile(tpl):
            texts.append(read(tpl))
        for old, new in (("None.\n", "- [ ] q\n"), ("- Location: harbour\n", ""), ("- Leads to: E01", "- Leads to: A09.C01.S01"),
                         ("A test premise.", "[Premise here]"), ("## A01 - Act\nAct goal.\n", "## A01 - Act\n"), ("- Status: complete", "- Status: wip")):
            texts.append(scenario_variant(SCENARIO.replace("SV-DRAFT", "SV-20261127-01"), old, new))
        specs = [spec]
        real = D.completeness_spec(D.load_pipeline(KIT))
        if real:
            specs.append(real)
        for sp in specs:
            pipe = json.loads(json.dumps(PIPELINE))
            pipe["scenario_completeness"] = sp
            write(self.p(".claude", "docs", "scenario", "scenario-pipeline.yaml"), json.dumps(pipe))
            full = dict(sp, approval=sp.get("approval") or {"approved_by": "user"})
            for t in texts:
                self.set_scenario(t)
                mine = sorted(set(self.codes(ignore_version=False)))
                theirs = [c for c in ref(t, full, None) if c != "SCN-12"]  # SCN-12 (approval) is scenario_status here
                self.assertEqual(mine, theirs, t[:200])

    def test_approve_refuses_an_incomplete_scenario_and_stamps_the_complete_one(self):
        self.set_scenario(scenario_variant(SCENARIO, "None.\n", "OPEN: who betrays the hero?\n"))
        rc, out, err = self.team("scenario", "approve", "--by", "user")
        self.assertEqual(rc, 1, out + err)
        self.assertIn("SCN-09", err)
        self.assertFalse(os.path.exists(self.p("production", "truth", "scenario-approval.json")))
        self.assertEqual(self.team("scenario", "check")[0], 1)
        self.set_scenario(SCENARIO.replace("\n", "\r\n"))  # CRLF: normalised before every check and the sha256
        v = self.approve_all()
        text = read(self.p("design", "scenario", "scenario.md"))
        self.assertTrue(text.startswith("<!-- scenario_version: %s -->" % v))
        self.assertIn("- scenario_version: %s" % v, text)
        self.assertNotIn("SV-DRAFT", text)
        st = D.scenario_status(self.root)
        self.assertTrue(st["approved"], st)
        self.assertEqual(self.team("scenario", "check")[0], 0)
        rec = json.loads(read(self.p("production", "truth", "scenario-approval.json")))
        self.assertEqual(rec["sha256"], D.scenario_sha(self.p("design", "scenario", "scenario.md")))
        # a forged record: sha of a re-stamped draft - the stamp and the record disagree
        self.set_scenario(text.replace(v, "SV-20990101-01"))
        rec["sha256"] = D.scenario_sha(self.p("design", "scenario", "scenario.md"))
        write(self.p("production", "truth", "scenario-approval.json"), json.dumps(rec))
        self.assertEqual(D.scenario_status(self.root)["problem"], "scenario_stamp_mismatch")

    def test_fallback_without_the_completeness_block_and_gaps(self):
        pipe = json.loads(json.dumps(PIPELINE))
        del pipe["scenario_completeness"]
        write(self.p(".claude", "docs", "scenario", "scenario-pipeline.yaml"), json.dumps(pipe))
        gaps = D.design_gaps(self.root)
        self.assertTrue(any("scenario_completeness" in g for g in gaps), gaps)
        self.assertTrue(any(g.startswith("milestones") for g in gaps), gaps)
        self.assertTrue(any(g.startswith("departments") for g in gaps), gaps)
        self.assertEqual(self.codes(), [])
        self.set_scenario(scenario_variant(SCENARIO, "None.\n", "- Who betrays the hero?\n"))
        self.assertIn("open_questions", self.codes())
        self.set_scenario(scenario_variant(SCENARIO, "## SC-TONE - Tone and themes\nDry.\n", ""))
        self.assertIn("section_missing", self.codes())
        rc, out, err = self.team("stage", "gaps")
        self.assertIn("GAP (design data", out)


class ScenarioFirstTests(Sandbox):
    """Hard gate: until the author approves the whole scenario no agent begins any stage after it, by no switch."""

    def begin(self, agent, *extra, env=None):
        return py(STEP, "begin", "c-%s" % agent, "--agent", agent, "--step", "work", *extra, root=self.root, env=env)

    def test_every_stage_and_every_agent_is_refused_until_approval(self):
        self.assertEqual(self.team("truth", "approve", "--by", "user")[0], 0)
        envs = [None, {"CCGS_STAGE_MODE": "off"}, {"CCGS_OWNERSHIP_MODE": "off"}, {"CCGS_LOCK_MODE": "off"}]
        for s in PIPELINE["stages"][1:]:
            for env in envs:
                rc, out, err = self.begin(s["owner"], "--stage", s["id"], env=env)
                self.assertEqual(rc, 1, (s["id"], env, out, err))
                self.assertIn("SCENARIO FIRST", out + err)
        rc, out, err = self.begin("producer")  # no stage, no paths: still production work
        self.assertEqual(rc, 1, out + err)
        rc, out, err = self.begin("writer", "--paths", "design/gdd/combat.md")
        self.assertEqual(rc, 1, out + err)
        rc, out, err = self.begin("lead-programmer", "--paths", "tools/build_helper.py,docs/notes.md")
        self.assertNotIn("SCENARIO FIRST", out + err)  # kit maintenance outside game data is not a stage (lock precheck still applies)
        self.assertEqual(self.guard("game-designer", "design/gdd/combat.md")[0], 2)
        self.assertEqual(self.guard("game-designer", "production/team/game-designer/proposals/scenario/SP-0001-x.md")[0], 0)
        self.assertEqual(self.team("scenario", "approve", "--by", "game-designer")[0], 1)  # agents never approve

    def test_draft_incomplete_or_changed_scenario_keeps_work_stopped(self):
        self.assertEqual(self.team("truth", "approve", "--by", "user")[0], 0)
        write(self.p("design", "scenario", "scenario.md"), scenario_variant(SCENARIO, "- Summary: turn happens.\n", ""))
        self.assertEqual(self.team("scenario", "approve", "--by", "user")[0], 1)
        self.assertEqual(self.begin("creative-director", "--stage", "concept.game-concept")[0], 1)
        write(self.p("design", "scenario", "scenario.md"), SCENARIO)
        self.assertEqual(self.team("scenario", "approve", "--by", "user")[0], 0)
        rc, out, err = self.begin("creative-director", "--stage", "concept.game-concept")
        self.assertEqual(rc, 0, out + err)
        with open(self.p("design", "scenario", "scenario.md"), "a", encoding="utf-8") as f:
            f.write("- Location: harbour gate\n")
        for s in PIPELINE["stages"][1:]:
            rc, out, err = self.begin(s["owner"], "--stage", s["id"])
            self.assertEqual(rc, 1, s["id"])
            self.assertIn("scenario_changed", out + err)


MILESTONE_PIPELINE = json.loads(json.dumps(PIPELINE))
MILESTONE_PIPELINE["departments"] = [
    {"id": "direction", "lead": "creative-director", "members": ["creative-director", "technical-director"],
     "approval_chain": ["creative-director", "technical-director", "producer"]},
    {"id": "game_design", "lead": "game-designer", "members": ["game-designer", "level-designer"], "approval_chain": ["game-designer", "creative-director"]},
    {"id": "narrative", "lead": "narrative-director", "members": ["narrative-director", "writer"], "approval_chain": ["narrative-director", "creative-director"]},
]
MILESTONE_PIPELINE["milestones"] = [
    {"id": "concept", "order": 1, "stages": ["author.scenario", "concept.game-concept", "concept.narrative-canon", "concept.art-bible"],
     "entry_criteria": [{"id": "MS-CONCEPT-EN-01", "type": "scenario_gate", "gate": "gate.whole-scenario"}],
     "exit_criteria": [
         {"id": "MS-CONCEPT-EX-01", "type": "stage_done", "stage": "concept.game-concept", "optional": False},
         {"id": "MS-CONCEPT-EX-02", "type": "stage_done", "stage": "concept.narrative-canon", "optional": False},
         {"id": "MS-CONCEPT-EX-03", "type": "stage_done", "stage": "concept.art-bible", "optional": True},
         {"id": "MS-CONCEPT-EX-04", "type": "exit_review", "record": "production/milestones/concept/exit-review.md",
          "approval_chain": ["creative-director", "technical-director", "producer"]},
         {"id": "MS-CONCEPT-EX-05", "type": "author_signoff", "record": "production/truth/milestone-concept-signoff.json"}]},
    {"id": "pre_production", "order": 2, "stages": ["systems-design.design-system", "systems-design.level-design"],
     "entry_criteria": [{"id": "MS-PRE-EN-01", "type": "milestone_exit", "milestone": "concept"}],
     "exit_criteria": [
         {"id": "MS-PRE-EX-01", "type": "stage_done", "stage": "systems-design.design-system"},
         {"id": "MS-PRE-EX-02", "type": "glob_none_with", "glob": "production/qa/bugs/*.md", "all_of": ["Severity: S1", "Status: open"]},
         {"id": "MS-PRE-EX-03", "type": "coverage", "source": "production/epics/*/EPIC.md", "rule": "prose"}]},
    {"id": "vertical_slice", "order": 3, "stages": ["production.implement", "production.content"],
     "entry_criteria": [{"id": "MS-VS-EN-01", "type": "milestone_exit", "milestone": "pre_production"}],
     "exit_criteria": [{"id": "MS-VS-EX-01", "type": "file_glob", "glob": "production/milestones/vertical_slice/slice-scope.md", "min": 1}]},
]


class MilestoneTests(Sandbox):
    """Next milestone only after every exit criterion of the one before; approvals follow the department chains."""
    pipeline = MILESTONE_PIPELINE

    def ms(self, *args):
        return self.team("milestone", *args)

    def test_milestone_gate_chains_and_author_signoff(self):
        self.approve_all()
        self.deliver_concept()
        ok, probs = D.stage_gate(self.root, "systems-design.design-system", "game-designer")
        self.assertFalse(ok)
        self.assertEqual({p["reason"] for p in probs}, {"milestone_entry"})
        self.assertEqual(self.ms("approve", "MS-CONCEPT-EX-04", "--by", "creative-director")[0], 1)  # no review record yet
        write(self.p("production", "milestones", "concept", "exit-review.md"), "# Concept exit review\n")
        rc, out, err = self.ms("approve", "MS-CONCEPT-EX-04", "--by", "technical-director")
        self.assertEqual(rc, 1)
        self.assertIn("next approval is creative-director", err)  # the department lead first
        for who in ("creative-director", "technical-director", "producer"):
            rc, out, err = self.ms("approve", "MS-CONCEPT-EX-04", "--by", who)
            self.assertEqual(rc, 0, err)
        self.assertEqual(self.ms("skip", "MS-CONCEPT-EX-03", "--by", "art-director")[0], 1)  # only the producer skips
        self.assertEqual(self.ms("skip", "MS-CONCEPT-EX-01", "--by", "producer")[0], 1)  # a required stage cannot be skipped
        self.assertEqual(self.ms("skip", "MS-CONCEPT-EX-03", "--by", "producer")[0], 0)
        self.assertFalse(D.stage_gate(self.root, "systems-design.design-system", "game-designer")[0])  # author sign-off missing
        rc, out, err = self.ms("signoff", "concept", "--by", "creative-director")
        self.assertEqual(rc, 1)
        self.assertIn("only the game author", err)
        self.assertEqual(self.ms("signoff", "concept", "--by", "user")[0], 0)
        self.assertTrue(D.stage_gate(self.root, "systems-design.design-system", "game-designer")[0])
        rc, out, err = py(STEP, "begin", "gd", "--agent", "game-designer", "--step", "x", "--stage", "systems-design.design-system", root=self.root)
        self.assertEqual(rc, 0, out + err)
        # vertical slice: pre_production must finish; the prose 'coverage' criterion is never met (design gap)
        reasons = {p["reason"] for p in D.stage_gate(self.root, "production.implement", "lead-programmer")[1]}
        self.assertIn("milestone_entry", reasons)
        write(self.p("production", "qa", "bugs", "B1.md"), "Severity: S1\nStatus: open\n")
        rc, out, err = self.ms("check", "pre_production")
        self.assertEqual(rc, 1)
        self.assertRegex(out, r"OPEN exit_ MS-PRE-EX-02 .*B1.md")
        self.assertRegex(out, r"OPEN exit_ MS-PRE-EX-03 .*design gap")
        self.assertTrue(any("coverage" in g and "MS-PRE-EX-03" in g for g in D.design_gaps(self.root)))
        rc, out, err = self.ms("check", "concept")
        self.assertEqual(rc, 0, out)
        # a scenario change re-opens the author's sign-off and the chain (they were made against the old version)
        with open(self.p("design", "scenario", "scenario.md"), "a", encoding="utf-8") as f:
            f.write("- Location: harbour gate\n")
        self.assertEqual(self.team("scenario", "approve", "--by", "user", "--changed-ids", "A01.C02")[0], 0)
        m = D.milestone_by_id(D.milestones(D.load_pipeline(self.root)), "concept")
        c = [x for x in m["exit_criteria"] if x["id"] == "MS-CONCEPT-EX-05"][0]
        self.assertFalse(D.criterion_state(self.root, D.load_pipeline(self.root), m, c)[0])


GATE_PIPELINE = json.loads(json.dumps(PIPELINE))
GATE_PIPELINE["gates"] = [{"id": "gate.whole-scenario", "after_stage": "author.scenario", "check": "scenario_completeness",
                           "rule": "whole scenario first"}]
for _s in GATE_PIPELINE["stages"][1:]:
    _s["starts_only_after"] = "gate.whole-scenario"
    _s["work_unit"] = "the whole scenario"
GATE_PIPELINE["stages"][-1]["starts_only_after"] = ["gate.whole-scenario", "production.implement"]
GATE_PIPELINE["enforcement_spec_for_technical_side"] = {k: "x" for k in D.IMPLEMENTED_SPEC}


class GateTests(Sandbox):
    """gates[] + stages[].starts_only_after: a gate id needs its check (SCN-01..12), a stage id needs that stage done."""
    pipeline = GATE_PIPELINE

    def test_whole_scenario_gate_and_starts_only_after_a_stage(self):
        rc, out, err = self.team("stage", "check", "concept.game-concept", "--agent", "creative-director")
        self.assertEqual(rc, 1)
        self.assertIn("gate_closed: gate.whole-scenario", err)
        self.assertEqual(D.validate(self.root), ([], []))
        self.approve_all()
        self.assertEqual(D.stage_gate(self.root, "concept.game-concept", "creative-director"), (True, []))
        pipe = D.load_pipeline(self.root)
        st = D.scenario_status(self.root, pipe)
        content = D.stage_by_id(pipe, "production.content")
        probs = D.starts_after_problems(self.root, pipe, content, st)
        self.assertEqual([p["reason"] for p in probs], ["starts_only_after"])
        self.assertIn("production.implement not done", probs[0]["detail"])
        self.deliver("production.implement", "lead-programmer", "level-designer", "Source/Game/AI/Brain.cpp", artifacts="code-ai")
        self.assertEqual(len(D.starts_after_problems(self.root, pipe, content, st)), 1)
        self.deliver("production.implement", "lead-programmer", "level-designer", "Source/Game/Main.cpp", artifacts="code-other")
        self.assertEqual(D.starts_after_problems(self.root, pipe, content, st), [])
        self.assertIn("work unit: the whole scenario", D.brief(self.root, "creative-director"))
        write(self.p("design", "scenario", "scenario.md"), read(self.p("design", "scenario", "scenario.md")) + "\nchanged\n")
        self.assertIn("gate_closed", [p["reason"] for p in D.stage_gate(self.root, "concept.game-concept")[1]])

    def test_validate_refuses_bad_references(self):
        pipe = json.loads(json.dumps(GATE_PIPELINE))
        pipe["stages"][1]["starts_only_after"] = "gate.nowhere"
        pipe["stages"][2]["starts_only_after"] = "production.content"
        pipe["gates"].append({"id": "gate.other", "check": "vibes"})
        del pipe["stages"][3]["starts_only_after"]
        pipe["enforcement_spec_for_technical_side"]["step_py_new_rule"] = ["x"]
        write(self.p(".claude", "docs", "scenario", "scenario-pipeline.yaml"), json.dumps(pipe))
        err, warn = D.validate(self.root)
        self.assertTrue(any("concept.game-concept: starts_only_after gate.nowhere is neither" in e for e in err), err)
        self.assertTrue(any("concept.narrative-canon: starts_only_after the later stage production.content" in e for e in err), err)
        self.assertTrue(any("gate gate.other: check 'vibes' is not implemented" in e for e in err), err)
        self.assertTrue(any("concept.art-bible: no starts_only_after" in w for w in warn), warn)
        self.assertIn("starts_only_after", [p["reason"] for p in D.stage_gate(self.root, "concept.game-concept")[1]])
        self.assertTrue(any("step_py_new_rule is new" in g for g in D.design_gaps(self.root)))

    def test_scenario_check_runs_scn_01_to_12(self):
        rc, out, err = self.team("scenario", "check")
        self.assertEqual(rc, 1)
        self.assertIn("SCN-12 FAIL", out)
        self.assertIn("content complete, not approved", out)
        self.approve_all()
        rc, out, err = self.team("scenario", "check")
        self.assertEqual(rc, 0, out)
        self.assertIn("SCN-12 ok", out)
        write(self.p("design", "scenario", "scenario.md"), read(self.p("design", "scenario", "scenario.md")).replace("None.\n", "- [ ] who?\n"))
        rc, out, err = self.team("scenario", "check")
        self.assertEqual(rc, 1)
        self.assertIn("open question", out)
        self.assertIn("SCN-12 FAIL", out)
        rc, out, err = py(STEP, "begin", "x", "--agent", "creative-director", "--step", "concept", "--stage", "concept.game-concept", root=self.root)
        self.assertNotEqual(rc, 0)
        self.assertIn("SCENARIO FIRST", out + err)


class ReconcileTests(Sandbox):
    """hierarchy.json 'owns' vs the pipeline: proposer roles are decided by the design data (superseded), other
    disagreements stay warnings (design decision); --apply moves them to owns_superseded, only for the author/owner."""

    def setUp(self):
        super().setUp()
        h = json.loads(read(self.p("production", "team", "hierarchy.json")))
        h["agents"]["writer"]["owns"] = ["design/gdd/", "production/team/writer/"]
        h["agents"]["level-designer"]["owns"] = ["design/art/"]
        write(self.p("production", "team", "hierarchy.json"), json.dumps(h))
        pipe = json.loads(json.dumps(PIPELINE))
        for a in pipe["artifacts"]:
            if a["id"] == "system-gdds":
                a["proposers"] = ["writer"]
        pipe["artifacts"].append(art("team-registry", "producer", ["production/team/*.json"], kind="production"))
        write(self.p(".claude", "docs", "scenario", "scenario-pipeline.yaml"), json.dumps(pipe))

    def test_proposer_roles_are_superseded_and_apply_is_guarded(self):
        err, warn = D.validate(self.root)
        self.assertEqual(err, [])
        self.assertEqual(len(warn), 1, warn)
        self.assertIn("level-designer owns design/art/**", warn[0])
        rc, out, _e = self.team("owner", "reconcile")
        self.assertIn("writer owns design/gdd/** -> the pipeline gives it to game-designer (system-gdds) SUPERSEDED", out)
        self.assertIn("level-designer owns design/art/** -> the pipeline gives it to art-director (art-bible) DESIGN DECISION", out)
        for who in ("writer", "creative-director"):
            rc, out, err = self.team("owner", "reconcile", "--apply", "--by", who)
            self.assertEqual(rc, 1, who)
        rc, out, err = self.team("owner", "reconcile", "--apply", "--by", "producer")  # owner of production/team/*.json
        self.assertEqual(rc, 0, err)
        h = json.loads(read(self.p("production", "team", "hierarchy.json")))
        self.assertEqual(h["agents"]["writer"]["owns"], ["production/team/writer/"])
        self.assertEqual([x["pattern"] for x in h["agents"]["writer"]["owns_superseded"]], ["design/gdd/**"])
        self.assertEqual(h["agents"]["level-designer"]["owns"], [])
        self.assertEqual(D.validate(self.root), ([], []))
        self.assertIn("already agrees", self.team("owner", "reconcile", "--apply", "--by", "user")[1])


CRITERION_FORMATS = {
    "story_status": {"required": ["stories", "scene_ids_source", "status_field", "status", "scope", "min_matches"],
                     "optional": ["ignore_status", "scope_note"],
                     "status_line_regex": "^(?:[-*] )?(?:\\*\\*)?{status_field}(?:\\*\\*)?:(?:\\*\\*)?\\s*(?:\\*\\*)?([A-Za-z0-9_][A-Za-z0-9_ ./-]*?)(?:\\*\\*)?\\s*$"},
    "coverage": {"required": ["source", "scene_ids_source", "against", "skip_cut_scenes", "id_match", "min_files"], "optional": ["require_field", "rule"]},
    "command": {"required": ["command", "evidence", "evidence_format", "expect"],
                "expect_keys": {"exit_code": "equal", "failed": "equal", "errors": "equal", "error_lines": "equal", "min_passed": "passed >= value",
                                "engine_pin": "equal", "configuration": "equal", "platform": "equal"}},
}
STORY = {"id": "MS-T-EX-01", "type": "story_status", "stories": "production/epics/*/story-*.md", "scene_ids_source": "stamp",
         "status_field": "Status", "status": "Done", "ignore_status": ["Cut"], "scope": {"kind": "all"}, "min_matches": 1}
COVER = {"id": "MS-T-EX-02", "type": "coverage", "source": "production/epics/*/EPIC.md", "scene_ids_source": "stamp",
         "against": "scenario_scene_ids", "skip_cut_scenes": True, "id_match": "prefix", "min_files": 1}
CMD = {"id": "MS-T-EX-03", "type": "command", "command": "python tools/never_run_me.py", "evidence": "production/milestones/t/evidence/run.json",
       "evidence_format": "ccgs.command-evidence/1", "expect": {"exit_code": 0, "failed": 0, "min_passed": 1}}
FORMAT_PIPELINE = json.loads(json.dumps(PIPELINE))
FORMAT_PIPELINE["criterion_formats"] = CRITERION_FORMATS
FORMAT_PIPELINE["milestones"] = [{"id": "t", "order": 1, "stages": [s["id"] for s in PIPELINE["stages"]], "entry_criteria": [],
                                  "exit_criteria": [STORY, COVER, CMD]}]


class CriterionFormatTests(Sandbox):
    """criterion_formats: story_status, coverage and command evidence - positive and negative fixtures; fail closed."""
    pipeline = FORMAT_PIPELINE

    def state(self, c, **over):
        c = dict(c, **over)
        pipe = D.load_pipeline(self.root)
        return D.criterion_state(self.root, pipe, D.milestones(pipe)[0], c)

    def md(self, rel, ids=None, body=""):
        head = ("<!-- scenario_version: SV-20261127-01 -->\n<!-- scenario_ids: %s -->\n" % ids) if ids else ""
        write(self.p(*rel.split("/")), head + body)

    def test_no_design_gap_for_the_three_types(self):
        self.assertEqual([g for g in D.design_gaps(self.root) if "criterion" in g], [])
        pipe = json.loads(json.dumps(FORMAT_PIPELINE))
        del pipe["criterion_formats"]["coverage"]
        del pipe["milestones"][0]["exit_criteria"][0]["min_matches"]
        write(self.p(".claude", "docs", "scenario", "scenario-pipeline.yaml"), json.dumps(pipe))
        gaps = D.design_gaps(self.root)
        self.assertTrue(any("criterion type coverage needs criterion_formats.coverage" in g for g in gaps), gaps)
        self.assertTrue(any("MS-T-EX-01 (story_status) lacks min_matches" in g for g in gaps), gaps)
        ok, why = self.state({k: v for k, v in STORY.items() if k != "min_matches"})
        self.assertFalse(ok)
        self.assertIn("lacks required field(s) min_matches", why)

    def test_story_status(self):
        ok, why = self.state(STORY)
        self.assertFalse(ok)
        self.assertIn("0 stories in scope", why)
        self.md("production/epics/e1/story-001.md", "A01.C01.S01", "# Story\n- **Status:** Done\n- Tier: MVP\n")
        self.assertEqual(self.state(STORY)[0], True)
        self.md("production/epics/e1/story-002.md", "A01.C02.S01", "# Story\nStatus: In Progress\nTier: Polish\n")
        ok, why = self.state(STORY)
        self.assertFalse(ok)
        self.assertIn("story-002.md (Status: In Progress)", why)
        self.assertTrue(self.state(STORY, scope={"kind": "field", "field": "Tier", "value": "MVP"})[0])
        ok, why = self.state(STORY, scope={"kind": "field", "field": "Tier", "value": "Gold"})
        self.assertIn("0 stories in scope", why)
        self.md("production/epics/e1/story-003.md", None, "# Story without a status line\n")
        self.assertIn("story-003.md (no Status line)", self.state(STORY)[1])
        write(self.p("production", "epics", "e1", "story-003.md"), "Status: Cut\n")
        write(self.p("production", "epics", "e1", "story-002.md"), "Status: Cut\n")
        self.assertTrue(self.state(STORY)[0])  # Cut stories are left out
        slice_ = {"kind": "scene_ids_of", "file": "production/milestones/vertical_slice/slice-scope.md"}
        self.assertIn("scope file production/milestones/vertical_slice/slice-scope.md missing", self.state(STORY, scope=slice_)[1])
        self.md("production/milestones/vertical_slice/slice-scope.md", None, "# no ids\n")
        self.assertIn("has no scenario_ids stamp", self.state(STORY, scope=slice_)[1])
        self.md("production/milestones/vertical_slice/slice-scope.md", "A01.C02")
        self.md("production/epics/e2/story-010.md", "A01.C02.S01", "Status: Review\n")
        ok, why = self.state(STORY, scope=slice_)
        self.assertFalse(ok)
        self.assertIn("story-010.md", why)
        self.assertNotIn("story-001.md", why)
        self.md("production/epics/e2/story-010.md", "A01.C02.S01", "Status: Done\n")
        self.assertTrue(self.state(STORY, scope=slice_)[0])
        self.assertIn("scope kind 'later' is unknown", self.state(STORY, scope={"kind": "later"})[1])
        self.assertIn("min_matches 'x' is not an integer", self.state(STORY, min_matches="x")[1])
        self.assertIn("need 9", self.state(STORY, min_matches=9)[1])

    def test_coverage(self):
        self.md("production/epics/e1/EPIC.md", "A01.C01")
        ok, why = self.state(COVER)
        self.assertFalse(ok)
        self.assertIn("approved scenario", why)
        self.approve_all()
        ok, why = self.state(COVER)
        self.assertFalse(ok)
        self.assertIn("1 of 3 scene(s) not covered: A01.C02.S01", why)
        self.md("production/epics/e2/EPIC.md", "A01.C0")  # whole segments only: A01.C0 covers nothing
        self.assertFalse(self.state(COVER)[0])
        self.md("production/epics/e2/EPIC.md", "A01.C02")
        self.assertTrue(self.state(COVER)[0])
        self.assertFalse(self.state(COVER, id_match="exact")[0])
        self.md("production/epics/e1/EPIC.md", "A01.C01.S01, A01.C01.S02")
        self.md("production/epics/e2/EPIC.md", "A01.C02.S01")
        self.assertTrue(self.state(COVER, id_match="exact")[0])
        self.assertIn("2 counting file(s) match production/epics/*/EPIC.md, need 5", self.state(COVER, min_files=5)[1])
        level = dict(COVER, source="design/levels/*.md", require_field={"field": "Map", "path_template": "Content/Maps/{value}.umap"})
        self.md("design/levels/harbour.md", "A01", "# Level\nMap: Harbour\n")
        ok, why = self.state(level)
        self.assertFalse(ok)
        self.assertIn("Content/Maps/Harbour.umap missing", why)
        write(self.p("Content", "Maps", "Harbour.umap"), "x")
        self.assertTrue(self.state(level)[0])
        self.assertIn("against 'stories' is not supported", self.state(COVER, against="stories")[1])
        self.assertIn("id_match 'fuzzy' is unknown", self.state(COVER, id_match="fuzzy")[1])
        sc = self.p("design", "scenario", "scenario.md")
        write(sc, read(sc) + "\nedited\n")  # coverage needs the approved text
        self.assertIn("approved scenario", self.state(COVER)[1])

    def evidence(self, **over):
        log = "production/milestones/t/evidence/run.log"
        write(self.p(*log.split("/")), "Ran 3 tests\nOK\n")
        import hashlib
        with open(self.p(*log.split("/")), "rb") as f:
            sha = hashlib.sha256(f.read()).hexdigest()
        st = D.scenario_status(self.root)
        d = {"schema": "ccgs.command-evidence/1", "command": CMD["command"], "exit_code": 0, "started_at": "2026-11-27T18:00:00Z",
             "finished_at": "2026-11-27T18:05:00Z", "scenario_version": st["version"], "log": log, "log_sha256": sha,
             "passed": 3, "failed": 0, "errors": 0, "by": "qa-lead"}
        for k, v in over.items():
            if v is D:
                d.pop(k, None)
            else:
                d[k] = v
        write(self.p(*CMD["evidence"].split("/")), json.dumps(d))
        return d

    def test_command_evidence_strict_and_never_run(self):
        ok, why = self.state(CMD)
        self.assertFalse(ok)
        self.assertIn("missing", why)
        self.approve_all()
        self.evidence()
        ok, why = self.state(CMD)
        self.assertTrue(ok, why)
        bad = {
            "lacks scenario_version": {"scenario_version": D},
            "lacks log_sha256": {"log_sha256": D},
            "schema 'ccgs.command-evidence/2'": {"schema": "ccgs.command-evidence/2"},
            "differs from the criterion's": {"command": "python tools/other.py"},
            "exit_code is not an integer": {"exit_code": "0"},
            "failed is not a non-negative integer": {"failed": -1},
            "started_at is not ISO 8601 UTC": {"started_at": "27/11/2026 18:00"},
            "finished_at is before started_at": {"finished_at": "2026-11-27T17:00:00Z"},
            "STALE: run against scenario SV-20200101-01": {"scenario_version": "SV-20200101-01"},
            "is not SV-YYYYMMDD-NN": {"scenario_version": "SV-DRAFT"},
            "log_sha256 does not match": {"log_sha256": "0" * 64},
            "is not a repo-relative path": {"log": "../outside.log"},
            "log production/x.log missing": {"log": "production/x.log"},
            "unknown field(s) verdict": {"verdict": "ok"},
            "engine_pin is not true/false": {"engine_pin": "yes"},
            "failed is 2, expected 0": {"failed": 2},
            "passed 0 < 1": {"passed": 0},
        }
        for needle, over in bad.items():
            self.evidence(**over)
            ok, why = self.state(CMD)
            self.assertFalse(ok, needle)
            self.assertIn(needle, why)
        write(self.p(*CMD["evidence"].split("/")), "{not json")
        self.assertIn("is not valid UTF-8 JSON", self.state(CMD)[1])
        write(self.p(*CMD["evidence"].split("/")), "[1, 2]")
        self.assertIn("is not a JSON object", self.state(CMD)[1])
        self.evidence(engine_pin=True, configuration="Shipping", platform="Win64")
        pkg = dict(CMD, expect={"exit_code": 0, "engine_pin": True, "configuration": "Shipping", "platform": "Win64"})
        self.assertTrue(self.state(pkg)[0])
        self.assertIn("configuration is 'Shipping', expected 'Development'", self.state(pkg, expect={"configuration": "Development"})[1])
        self.assertIn("error_lines missing in the evidence", self.state(pkg, expect={"error_lines": 0})[1])
        self.assertIn("expect key speed is unknown", self.state(pkg, expect={"speed": 1})[1])
        self.assertIn("evidence_format 'junit' is not supported", self.state(CMD, evidence_format="junit")[1])
        sc = self.p("design", "scenario", "scenario.md")
        write(sc, read(sc).replace("Act goal.", "Act goal, revised."))
        rc, out, err = self.team("scenario", "approve", "--by", "user", "--changed-ids", "A01")
        self.assertEqual(rc, 0, err)
        self.evidence()  # current version
        d = json.loads(read(self.p(*CMD["evidence"].split("/"))))
        d["scenario_version"] = re.sub(r"\d{2}$", lambda m: "%02d" % (int(m.group(0)) - 1), d["scenario_version"])
        write(self.p(*CMD["evidence"].split("/")), json.dumps(d))
        self.assertIn("STALE", self.state(CMD)[1])  # a scenario change makes old evidence stale
        self.assertFalse(os.path.exists(self.p("tools", "never_run_me.py")))
        src = read(D.__file__)
        for call in ("subprocess", "os.system", "Popen", "os.exec"):
            self.assertNotIn(call, src)  # the gate has no way to run a command
        rc, out, err = self.team("milestone", "check", "t")
        self.assertEqual(rc, 1)
        self.assertIn("MS-T-EX-03", out)
        self.assertNotIn("design gap", out)


if __name__ == "__main__":
    unittest.main(verbosity=1)
