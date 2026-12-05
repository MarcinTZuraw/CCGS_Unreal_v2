"""Skill index lint: every catalogued skill carries the routing fields, and example tasks resolve to the right skills.

Fields (CCGS Skill Testing Framework/catalog.yaml, per skill): plugin (name or "none"), role, engine (5.7/5.8),
content_kind and keywords. Agents consult `python tools/skill_index.py "<task>"` first (default `--top 2`) and read only matching skills.
Regenerate the fields with `python tools/skill_index_build.py` after adding a skill.
"""
import os, sys, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import skill_index  # noqa: E402

ROLES = {"programming", "tech-art/perf", "env-art", "level-design", "game-design", "QA", "audio", "animation",
         "narrative", "production", "build/devops", "ui/ux"}
KINDS = {"cpp", "blueprint", "mesh", "texture", "material", "vfx", "sound", "animation", "level", "config", "python", "docs"}

# (task, pin or None, skills of which at least one MUST be in the top 3)
FIXTURE = [
    ("Build a day night cycle with a moving sun and moon", None, {"ue-sky-time-of-day"}),
    ("Make rain wet the ground and form puddles", None, {"ue-weather-precipitation-surfaces"}),
    ("Blend weather presets from clear to storm with a transition", None, {"ue-weather-state-system"}),
    ("Add a smart object bench that NPCs can claim", None, {"ue-smart-objects"}),
    ("Set up OpenXR for a Quest headset", None, {"ue-xr-openxr"}),
    ("Flamethrower weapon effect", None, {"ue-niagara-flamethrower"}),
    ("Landscape grass on a painted layer with RVT", None, {"ue-landscape-rvt-and-grass"}),
    ("Which string type, FText or FString, for a UI label", None, {"ue-core-types-and-containers"}),
    ("Start PIE from a python script and check actors", None, {"ue-pie-python"}),
    ("MetaHuman LOD settings for NPCs", None, {"ue-metahuman-runtime"}),
    ("Import FBX through Interchange", None, {"ue-interchange-58", "ue-import-interchange"}),
    ("Add a device profile for an Android low tier", None, {"ue-platform-targets"}),
    ("Debug AI with the visual logger", None, {"ue-debugging-techniques"}),
    ("Make a master material with instances", None, {"ue-master-material-authoring"}),
    ("Custom niagara module versioning", None, {"ue-niagara-custom-modules"}),
    ("Character dissolves into particles", None, {"ue-niagara-mesh-disintegration"}),
    ("Sculpt terrain with edit layers and paint foliage", None, {"ue-landscape-and-foliage"}),
    ("MetaHuman crowd with Mass", "5.8", {"ue-metahuman-crowds"}),
    ("Niagara VFX budget audit with stat niagara", None, {"ue-niagara-vfx"}),
    ("Speed up cook iteration with Zen server incremental cooking", None, {"ue-build-package"}),
    ("Package a shipping build with RunUAT BuildCookRun", None, {"ue-build-package"}),
    ("Run the automation tests headless on both engines and report the verdict", None, {"ue-headless-tests"}),
    ("Gauntlet boot test before running tests", None, {"ue-headless-tests"}),
    ("ue-asset-import a static mesh with licence tags from a terminal script", None, {"ue-import-interchange"}),
]

# merged skills: old name -> skill that now holds it (catalog `aliases`, SKILL.md frontmatter `aliases`)
ALIASES = {"ue-niagara": "ue-niagara-vfx", "ue-packaging": "ue-build-package", "ue-cook-iteration": "ue-build-package",
           "ue-blueprints": "ue5-blueprint-specialist", "ue-cpp-gameplay": "ue5-cpp-programmer",
           "ue-asset-import": "ue-import-interchange"}


class SkillIndex(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.idx = skill_index.load()
        cls.disk = sorted(d for d in os.listdir(os.path.join(ROOT, ".claude", "skills"))
                          if os.path.isfile(os.path.join(ROOT, ".claude", "skills", d, "SKILL.md")))

    def test_every_skill_is_indexed(self):
        self.assertEqual(sorted(set(self.disk) - set(self.idx)), [], "skills missing from catalog")

    def test_fields_present_and_valid(self):
        bad = []
        for n, e in self.idx.items():
            for f in skill_index.FIELDS:
                if f == "aliases":  # optional: only merged skills have it
                    continue
                if f not in e or e[f] in ("", []):
                    bad.append((n, f, "missing"))
            if not isinstance(e.get("plugin"), str):
                bad.append((n, "plugin", "not a single name"))
            if not set(e.get("role", [])) <= ROLES:
                bad.append((n, "role", sorted(set(e.get("role", [])) - ROLES)))
            if not e.get("engine") or not set(e["engine"]) <= {"5.7", "5.8"}:
                bad.append((n, "engine", e.get("engine")))
            if not set(e.get("content_kind", [])) <= KINDS:
                bad.append((n, "content_kind", sorted(set(e.get("content_kind", [])) - KINDS)))
            if len(e.get("keywords", [])) < 3:
                bad.append((n, "keywords", "fewer than 3"))
        self.assertEqual(bad, [])

    def test_polish_task_warns_index_query_not_english(self):
        import io
        from contextlib import redirect_stderr
        err = io.StringIO()
        with redirect_stderr(err):
            skill_index.main(["scenariusz gry"])
        self.assertIn("INDEX_QUERY_NOT_ENGLISH", err.getvalue())

    def test_default_top_is_two(self):
        got = skill_index.resolve("Import FBX through Interchange", index=self.idx)
        self.assertLessEqual(len(got), 2)

    def test_fixture_tasks_resolve(self):
        miss = []
        for task, pin, want in FIXTURE:
            got = skill_index.resolve(task, pin=pin, top=3, index=self.idx)
            if not (want & set(got)):
                miss.append((task, sorted(want), got))
        self.assertEqual(miss, [], "example tasks did not resolve to the expected skills")

    def test_aliases_point_to_live_skills(self):
        for old, new in ALIASES.items():
            self.assertNotIn(old, self.disk, "merged skill folder must be gone: %s" % old)
            self.assertIn(new, self.disk)
            self.assertEqual(skill_index.canonical(old, index=self.idx), new)
        for n, e in self.idx.items():
            for a in e.get("aliases") or []:
                self.assertNotIn(a, self.disk, "alias %s of %s is also a live skill" % (a, n))

    def test_agents_route_through_the_index_and_load_assigned_skills(self):
        ag = os.path.join(ROOT, ".claude", "agents")
        bad = []
        for f in sorted(os.listdir(ag)):
            t = open(os.path.join(ag, f), encoding="utf-8").read()
            if "<!-- skill-routing:begin" not in t:
                continue
            block = t.split("<!-- skill-routing:begin", 1)[1].split("<!-- skill-routing:end", 1)[0]
            for need in ("tools/skill_index.py", "**Load rule (binding):**", "Skills loaded:"):
                if need not in block:
                    bad.append((f, need))
        self.assertEqual(bad, [])

    def test_allowlist_keeps_named_plugins_and_required_deps(self):
        names = skill_index.engine_plugin_allowlist(os.path.join(ROOT, "project.yaml"), "5.7")
        self.assertEqual(len(names), 39)
        self.assertIn("GameplayAbilities", names)
        self.assertNotIn("BuffSystem", names)
        expanded = skill_index.expand_allowlist(names, "5.7")
        self.assertIn("Fracture", expanded)  # GeometryCollectionPlugin required dependency, 5.7.4 .uplugin
        self.assertNotIn("BuffSystem", expanded)
        self.assertIn("HairStrands", expanded)
        bare = skill_index.resolve("buff status effect stack", top=5, index=self.idx)
        self.assertIn("plugin-buffsystem-buff-table-design", bare)
        gated = skill_index.resolve("buff status effect stack", index=self.idx, plugins=expanded)
        self.assertNotIn("plugin-buffsystem-buff-table-design", gated)

    def test_uproject_disables_only_explicit_false(self):
        import json, tempfile
        body = {"Plugins": [{"Name": "Niagara", "Enabled": False}, {"Name": "Interchange", "Enabled": True}]}
        with tempfile.NamedTemporaryFile("w", suffix=".uproject", delete=False, encoding="utf-8") as f:
            json.dump(body, f)
            path = f.name
        try:
            self.assertEqual(skill_index.disabled_plugins(path), {"Niagara"})
        finally:
            os.remove(path)

    def test_pin_filter_excludes_other_pin_skills(self):
        got = skill_index.resolve("MetaHuman crowd with Mass", pin="5.7", top=10, index=self.idx)
        self.assertNotIn("ue-metahuman-crowds", got)  # 5.8-only plugin


if __name__ == "__main__":
    unittest.main()
