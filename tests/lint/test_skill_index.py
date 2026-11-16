"""Skill index lint: every catalogued skill carries the routing fields, and example tasks resolve to the right skills.

Fields (CCGS Skill Testing Framework/catalog.yaml, per skill): plugin (name or "none"), role, engine (5.7/5.8),
content_kind and keywords. Agents consult `python tools/skill_index.py "<task>"` first and read only matching skills.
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
]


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

    def test_fixture_tasks_resolve(self):
        miss = []
        for task, pin, want in FIXTURE:
            got = skill_index.resolve(task, pin=pin, top=3, index=self.idx)
            if not (want & set(got)):
                miss.append((task, sorted(want), got))
        self.assertEqual(miss, [], "example tasks did not resolve to the expected skills")

    def test_pin_filter_excludes_other_pin_skills(self):
        got = skill_index.resolve("MetaHuman crowd with Mass", pin="5.7", top=10, index=self.idx)
        self.assertNotIn("ue-metahuman-crowds", got)  # 5.8-only plugin


if __name__ == "__main__":
    unittest.main()
