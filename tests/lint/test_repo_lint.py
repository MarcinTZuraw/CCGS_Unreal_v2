"""Regression tests for defects found in the 2026-10-18 rigorous review.
Sources: Claude Code docs (skills/sub-agents/settings/permissions), Godot 4.6 docs. Run: python tests/lint/test_repo_lint.py"""
import glob, json, os, re, sys, unittest
import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
os.chdir(ROOT)

# https://code.claude.com/docs/en/sub-agents (frontmatter reference)
AGENT_FIELDS = {"name", "description", "tools", "disallowedTools", "model", "permissionMode", "maxTurns",
                "autoCompactWindow", "skills", "mcpServers", "hooks", "memory", "background", "omitClaudeMd",
                "effort", "isolation", "color", "initialPrompt", "experimental"}
# https://code.claude.com/docs/en/skills (frontmatter reference)
SKILL_FIELDS = {"name", "description", "when_to_use", "argument-hint", "arguments", "disable-model-invocation",
                "user-invocable", "allowed-tools", "disallowed-tools", "model", "effort", "context", "agent",
                "background", "hooks", "paths", "shell", "metadata", "license", "compatibility"}
# Fields the docs do not define; Claude Code ignores them silently. Used only by this repo's own tooling.
LOCAL_SKILL_FIELDS = {"owners", "source", "copyright", "upstream-name", "engine-pin", "aliases"}

def fm(path):
    t = open(path, encoding="utf-8").read()
    m = re.match(r"---\r?\n(.*?)\r?\n---", t, re.S)
    assert m, "no frontmatter: " + path
    return yaml.safe_load(m.group(1)), t

def tracked(patterns):
    out = []
    for p in patterns:
        out += glob.glob(p, recursive=True)
    return [f for f in out if "_wylaczone_agenci" not in f and os.sep + ".git" + os.sep not in f]

class Frontmatter(unittest.TestCase):
    def test_agents(self):
        skills = {os.path.basename(os.path.dirname(f)) for f in glob.glob(".claude/skills/*/SKILL.md")}
        for f in glob.glob(".claude/agents/*.md"):
            d, _ = fm(f)
            self.assertFalse(set(d) - AGENT_FIELDS, f)
            self.assertTrue(d.get("name") and d.get("description"), f)
            self.assertIsInstance(d["maxTurns"], int, f)
            self.assertIn(d["model"], ("inherit", "sonnet", "opus", "haiku"), f)
            for s in d.get("skills") or []:
                self.assertIn(s, skills, f)

    def test_skills(self):
        for f in glob.glob(".claude/skills/*/SKILL.md"):
            d, _ = fm(f)
            self.assertFalse(set(d) - SKILL_FIELDS - LOCAL_SKILL_FIELDS, f)
            self.assertTrue(d.get("description"), f)
            self.assertLessEqual(len(str(d["description"]) + str(d.get("when_to_use", ""))), 1536, f)
            # issue Donchitos/Claude-Code-Game-Studios#72: `agent:` without `context: fork` is ignored by Claude Code
            if "agent" in d:
                self.assertEqual(d.get("context"), "fork", f)

class Scripts(unittest.TestCase):
    def test_lf_endings(self):
        for f in tracked([".claude/**/*.sh", ".claude/**/*.py", "tools/*.sh", "tools/*.py", "tests/**/*.py", ".github/**/*.yml"]):
            self.assertNotIn(b"\r", open(f, "rb").read(), f)

    def test_ps1_ascii_or_bom(self):
        # Windows PowerShell 5.1 reads BOM-less files as ANSI.
        for f in tracked(["**/*.ps1"]):
            d = open(f, "rb").read()
            self.assertTrue(d.startswith(b"\xef\xbb\xbf") or all(b < 128 for b in d), f)

    def test_no_unquoted_find_substitution(self):
        # `grep ... $(find ...)` word-splits paths with spaces / Polish characters.
        for f in tracked([".claude/**/*.sh"]):
            for n, line in enumerate(open(f, encoding="utf-8"), 1):
                if re.search(r"^\s*(?!.*=\s*\$\()[^#]*\s\$\(find ", line):
                    self.fail("%s:%d unquoted $(find ...)" % (f, n))

class Settings(unittest.TestCase):
    def setUp(self):
        self.s = json.load(open(".claude/settings.json", encoding="utf-8"))

    def test_allow_rules_have_space_before_wildcard(self):
        # https://code.claude.com/docs/en/permissions : `Bash(ls*)` also matches `lsof`
        for r in self.s["permissions"]["allow"]:
            self.assertIsNone(re.match(r"^Bash\(.*[^ )]\*\)$", r), r)

    def test_hooks(self):
        for ev, groups in self.s["hooks"].items():
            for g in groups:
                for h in g["hooks"]:
                    self.assertEqual(h["type"], "command")
                    self.assertIn(h.get("onFailure", "continue"), ("continue", "block"))
                    m = re.search(r'/\.claude/hooks/([A-Za-z0-9_.-]+\.sh)', h["command"])
                    if m:
                        self.assertTrue(os.path.isfile(".claude/hooks/" + m.group(1)), h["command"])

    def test_guard_registered_first_for_bash(self):
        first = self.s["hooks"]["PreToolUse"][0]
        self.assertIn("guard-paths.sh", first["hooks"][0]["command"])
        self.assertEqual(first["hooks"][0].get("onFailure"), "block")

class CI(unittest.TestCase):
    def test_actions_pinned_to_sha(self):
        for f in glob.glob(".github/workflows/*.yml"):
            for n, line in enumerate(open(f, encoding="utf-8"), 1):
                m = re.search(r"uses:\s*([^\s@]+)@(\S+)", line)
                if m and not m.group(1).startswith("./"):
                    self.assertRegex(m.group(2), r"^[0-9a-f]{40}$", "%s:%d" % (f, n))

    def test_yaml_parses(self):
        for f in glob.glob(".github/workflows/*.yml"):
            yaml.safe_load(open(f, encoding="utf-8"))

class GodotSkills(unittest.TestCase):
    def test_pinned_version_not_misattributed(self):
        # TileMapLayer exists since Godot 4.3 (TileMap deprecated in 4.3) - it is not a 4.7 feature.
        tile = ".claude/skills/gd-tilemap/SKILL.md"
        if not os.path.isfile(tile):
            tile = "_wylaczone_agenci/skills_godot/gd-tilemap/SKILL.md"
        t = open(tile, encoding="utf-8").read()
        self.assertNotIn("(4.7 TileMapLayer)", t)
        for f in glob.glob(".claude/skills/gd-*/SKILL.md"):
            d, body = fm(f)
            self.assertNotIn("Godot 4.7", str(d["description"]).replace("(Godot 4.6)", ""), f)
            self.assertNotIn("Targets **Godot 4.7**", body, f)

class Docs(unittest.TestCase):
    def test_counts(self):
        agents = len(glob.glob(".claude/agents/*.md"))
        skills = len(glob.glob(".claude/skills/*/SKILL.md"))
        slash = sum(1 for f in glob.glob(".claude/skills/*/SKILL.md") if fm(f)[0].get("user-invocable", True) is not False)
        self.assertEqual((agents, skills, slash), (40, 512, 110))
        for f in ("README.md", "README_UNREAL_EDITION.md"):
            t = open(f, encoding="utf-8").read()
            self.assertIn("40 agent", t); self.assertIn("512", t); self.assertIn("512", t)
        g = open("docs/WORKFLOW-GUIDE.md", encoding="utf-8").read()
        self.assertNotIn("49-agent", g)
        listed = set(re.findall(r"^\| `/([a-z0-9-]+)", g[g.find("## Appendix B"):], re.M))
        for f in glob.glob(".claude/skills/*/SKILL.md"):
            if fm(f)[0].get("user-invocable", True) is not False:
                self.assertIn(os.path.basename(os.path.dirname(f)), listed, f)

    def test_catalog_specs_exist(self):
        c = yaml.safe_load(open("CCGS Skill Testing Framework/catalog.yaml", encoding="utf-8"))
        for e in c["skills"] + c["agents"]:
            self.assertTrue(e.get("spec") and os.path.exists(e["spec"]), e["name"])

    def test_doc_links_use_4_6(self):
        for f in glob.glob("docs/standards/*.md"):
            self.assertNotIn("docs.godotengine.org/en/stable", open(f, encoding="utf-8").read(), f)

if __name__ == "__main__":
    unittest.main()
