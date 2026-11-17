"""Skill catalog lint: every skill folder has exactly one catalog entry and every catalog entry has a folder.

A skill folder is `.claude/skills/<name>/` containing a file named exactly `SKILL.md` (case-sensitive).
Nested files (for example `references/*-skill.md`) are not skills. Catalog entries are the `  - name:` keys
in the `skills:` section of `CCGS Skill Testing Framework/catalog.yaml` (the `agents:` section is excluded);
`aliases:` lists of merged skills are not entries. `_wylaczone_agenci/` (disabled Godot skills) is not counted.
"""
import os, re, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SKILLS = os.path.join(ROOT, ".claude", "skills")
CATALOG = os.path.join(ROOT, "CCGS Skill Testing Framework", "catalog.yaml")


def skill_folders():
    return sorted(d for d in os.listdir(SKILLS)
                  if os.path.isdir(os.path.join(SKILLS, d)) and "SKILL.md" in os.listdir(os.path.join(SKILLS, d)))


def catalog_names():
    text = open(CATALOG, encoding="utf-8").read()
    head = re.split(r"(?m)^agents:\s*$", text, maxsplit=1)[0]
    return re.findall(r"(?m)^  - name: (\S+)\s*$", head)


class SkillCatalogCount(unittest.TestCase):
    def test_no_duplicate_catalog_entries(self):
        names = catalog_names()
        self.assertEqual(sorted({n for n in names if names.count(n) > 1}), [])

    def test_every_folder_has_an_entry_and_back(self):
        folders, names = set(skill_folders()), set(catalog_names())
        self.assertEqual(sorted(folders - names), [], "skill folders without a catalog entry")
        self.assertEqual(sorted(names - folders), [], "catalog entries without a skill folder")

    def test_counts_match(self):
        self.assertEqual(len(skill_folders()), len(catalog_names()))

    def test_aliases_are_not_folders(self):
        text = open(CATALOG, encoding="utf-8").read()
        aliases = [a.strip() for m in re.findall(r"(?m)^\s+aliases: \[(.*)\]\s*$", text) for a in m.split(",") if a.strip()]
        self.assertEqual(sorted(set(aliases) & set(skill_folders())), [], "an alias still has its own folder")


if __name__ == "__main__":
    unittest.main()
