#!/usr/bin/env python3
"""Generic repository integrity test (stdlib + PyYAML optional): references, catalog <-> files, frontmatter,
JSON/YAML parseability, hierarchy <-> agents/skills, hooks wiring, counts quoted in README. Works on any CCGS variant:
counts are discovered, never hard-coded. Run: python tools/test_repo_integrity.py"""
import glob, json, os, re, subprocess, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
os.chdir(ROOT)
try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

FM = re.compile(r"\A\ufeff?---\r?\n(.*?)\r?\n---", re.S)
SKIP = ("_wylaczone_agenci", ".git" + os.sep, "node_modules")


def frontmatter(path):
    m = FM.match(open(path, encoding="utf-8").read())
    return (yaml.safe_load(m.group(1)) or {}) if (m and yaml) else ({} if m else None)


def agents():
    return {os.path.basename(f)[:-3]: f for f in glob.glob(".claude/agents/*.md")}


def skills():
    return {os.path.basename(os.path.dirname(f)): f for f in glob.glob(".claude/skills/*/SKILL.md")}


@unittest.skipIf(yaml is None, "PyYAML missing")
class Integrity(unittest.TestCase):
    def test_every_skill_dir_has_skill_md(self):
        for d in os.listdir(".claude/skills"):
            if os.path.isdir(os.path.join(".claude/skills", d)):
                self.assertTrue(os.path.isfile(".claude/skills/%s/SKILL.md" % d), d)

    def test_frontmatter_names_match_files(self):
        for n, f in agents().items():
            fm = frontmatter(f)
            self.assertIsNotNone(fm, f)
            self.assertEqual(fm.get("name"), n, f)
            self.assertTrue(fm.get("description"), f)
        for n, f in skills().items():
            fm = frontmatter(f)
            self.assertIsNotNone(fm, f)
            self.assertEqual(fm.get("name"), n, f)
            self.assertTrue(fm.get("description"), f)

    def test_catalog_matches_files_both_ways(self):
        c = yaml.safe_load(open("CCGS Skill Testing Framework/catalog.yaml", encoding="utf-8"))
        cs = {e["name"]: e for e in c["skills"]}
        ca = {e["name"]: e for e in c["agents"]}
        self.assertEqual(set(cs), set(skills()))
        self.assertEqual(set(ca), set(agents()))
        for e in list(cs.values()) + list(ca.values()):
            self.assertTrue(e.get("spec") and os.path.isfile(e["spec"]), e["name"])

    def test_hierarchy_matches_agents_and_skills(self):
        h = json.load(open("production/team/hierarchy.json", encoding="utf-8"))["agents"]
        ag = set(agents())
        for n, v in h.items():
            if not v.get("engine"):
                self.assertIn(n, ag, "hierarchy entry without agent file: " + n)
            for s in v.get("skills", []):
                self.assertIn(s, skills(), "%s -> skill %s" % (n, s))
        for n in ag:
            self.assertIn(n, h, "agent without hierarchy entry: " + n)

    def test_json_and_yaml_parse(self):
        for p in glob.glob("**/*.json", recursive=True) + glob.glob(".claude/**/*.json", recursive=True):
            if not any(s in p for s in SKIP):
                json.load(open(p, encoding="utf-8-sig"))
        for p in glob.glob("**/*.y*ml", recursive=True) + glob.glob(".github/**/*.yml", recursive=True):
            if not any(s in p for s in SKIP):
                list(yaml.safe_load_all(open(p, encoding="utf-8")))

    def test_settings_hooks_exist_and_parse(self):
        s = json.load(open(".claude/settings.json", encoding="utf-8"))
        for groups in s["hooks"].values():
            for g in groups:
                for h in g["hooks"]:
                    m = re.search(r"\.claude/hooks/([\w.-]+\.sh)", h["command"])
                    if m:
                        path = ".claude/hooks/" + m.group(1)
                        self.assertTrue(os.path.isfile(path), path)
                        self.assertEqual(subprocess.run(["bash", "-n", path]).returncode, 0, path)

    def test_markdown_relative_links_resolve(self):
        link = re.compile(r"\]\((?!https?:|mailto:|#)([^)\s#]+)(?:#[^)]*)?\)")
        bad = []
        for p in glob.glob("*.md") + glob.glob("docs/**/*.md", recursive=True) + glob.glob(".claude/docs/**/*.md", recursive=True):
            if any(s in p for s in SKIP) or p.endswith(("CHANGELOG.md", "UPGRADING.md")):
                continue
            for m in link.finditer(open(p, encoding="utf-8").read()):
                t = m.group(1)
                if "/" not in t and "." not in t:
                    continue  # placeholder such as [text](link) in templates
                if not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(p), t))) and not os.path.exists(t):
                    bad.append("%s -> %s" % (p, t))
        self.assertEqual(bad, [])

    def test_backticked_repo_files_exist(self):
        """Backticked references to concrete kit/doc files must exist (runtime-generated docs such as docs/architecture/* are out of scope)."""
        pat = re.compile(r"`((?:tools/[A-Za-z0-9_.\-]+|docs/(?:standards/)?[A-Za-z0-9_.\-]+|\.claude/(?:rules|hooks|scripts)/[A-Za-z0-9_.\-]+|\.claude/docs/[A-Za-z0-9_.\-]+)\.(?:py|sh|md|json|yaml|ps1))`")
        bad = set()
        for p in glob.glob("*.md") + glob.glob("docs/*.md") + glob.glob(".claude/rules/*.md"):
            if p == "UPGRADING.md":
                continue  # historical upstream upgrade notes
            for m in pat.finditer(open(p, encoding="utf-8").read()):
                t = m.group(1)
                if re.search(r"(tech-debt-register|consistency-failures|CHANGELOG|PATCH-NOTES-STYLE|patch-notes-template)", t) or "engine-reference/unreal" in t:
                    continue  # documented as shared-kit references (see team-protocol-godot.md)
                if not os.path.exists(t):
                    bad.add("%s -> %s" % (p, t))
        self.assertEqual(sorted(bad), [])

    def test_counts_quoted_in_readme_match(self):
        t = open("README.md", encoding="utf-8").read()
        m = re.search(r"(\d+) agents\. (\d+) skills", t)
        if m:
            self.assertEqual((int(m.group(1)), int(m.group(2))), (len(agents()), len(skills())))

    def test_toolchain_registry_consistent(self):
        d = json.load(open("production/toolchain.json", encoding="utf-8"))
        self.assertEqual((d["version"], d["spec"]), (1, "1.2"))
        h = json.load(open("production/team/hierarchy.json", encoding="utf-8"))["agents"]
        cats = {e["category"] for e in d["entries"]}
        for n, v in h.items():
            for c in v.get("tools", []):
                self.assertIn(c, cats, "%s needs category %s missing in registry" % (n, c))

    def test_scripts_are_lf(self):
        for p in glob.glob(".claude/**/*.sh", recursive=True) + glob.glob("tools/*.sh") + glob.glob("tools/*.py"):
            self.assertNotIn(b"\r", open(p, "rb").read(), p)


if __name__ == "__main__":
    unittest.main()
