"""Every skill has an owning agent; every agent only names skills that exist.

Owners live in each SKILL.md frontmatter (`owners: [owner, consumer, ...]`, first = owner).
catalog.yaml mirrors them (`owner`, `consumers`) and each agent carries a generated
"Skill routing" block between skill-routing markers.
"""
import os, re, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SK = os.path.join(ROOT, ".claude", "skills")
AG = os.path.join(ROOT, ".claude", "agents")
CAT = os.path.join(ROOT, "CCGS Skill Testing Framework", "catalog.yaml")
BEGIN, END = "<!-- skill-routing:begin", "<!-- skill-routing:end -->"


def rd(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def frontmatter(text):
    m = re.match(r"---\r?\n(.*?)\r?\n---", text, re.S)
    return m.group(1) if m else ""


def flist(fm, key):
    m = re.search(r"^%s:\s*\[(.*?)\]\s*$" % key, fm, re.M)
    if not m:
        return None
    return [x.strip() for x in m.group(1).split(",") if x.strip()]


class SkillOwnership(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.skills = sorted(d for d in os.listdir(SK) if os.path.isfile(os.path.join(SK, d, "SKILL.md")))
        cls.agents = {f[:-3]: rd(os.path.join(AG, f)) for f in os.listdir(AG) if f.endswith(".md")}
        cls.owners = {s: flist(frontmatter(rd(os.path.join(SK, s, "SKILL.md"))), "owners") for s in cls.skills}

    def test_every_skill_has_existing_owner_agents(self):
        bad = [(s, o) for s, o in self.owners.items() if not o]
        self.assertEqual(bad, [], "skills without owners")
        unknown = [(s, a) for s, o in self.owners.items() for a in o if a not in self.agents]
        self.assertEqual(unknown, [], "owners that are not agents")

    def test_owner_agent_routes_the_skill(self):
        miss = []
        for s, o in self.owners.items():
            for i, a in enumerate(o):
                block = self.block(a)
                if s in (flist(frontmatter(self.agents[a]), "skills") or []) and "**Preloaded:**" in block:
                    continue
                label = "**Owner of:**" if i == 0 else "**Also uses:**"
                line = next((l for l in block.splitlines() if l.startswith(label)), "")
                if "`%s`" % s not in line:
                    miss.append((s, a, label))
        self.assertEqual(miss, [], "agent routing does not list the skill")

    def block(self, agent):
        t = self.agents[agent]
        i, j = t.find(BEGIN), t.find(END)
        return t[i:j] if i >= 0 and j > i else ""

    def test_agents_reference_only_existing_skills(self):
        bad = []
        for a, t in self.agents.items():
            for s in flist(frontmatter(t), "skills") or []:
                if s not in self.skills:
                    bad.append((a, "frontmatter", s))
            for s in re.findall(r"`([a-z0-9][a-z0-9-]+)`", self.block(a)):
                if s not in self.skills:
                    bad.append((a, "routing", s))
            for s in re.findall(r"\.claude/skills/([a-z0-9-]+)/", t):
                if s not in self.skills:
                    bad.append((a, "path", s))
        self.assertEqual(bad, [], "agents name skills that do not exist")

    def test_every_agent_has_a_routing_block(self):
        self.assertEqual(sorted(a for a in self.agents if not self.block(a)), [])

    def test_catalog_mirrors_owners(self):
        cat = rd(CAT).split("\nagents:", 1)[0]
        rows = re.findall(r"(?m)^  - name: (\S+)\n(?:    .*\n)*?    owner: (\S+)\n    consumers: \[(.*?)\]", cat)
        got = {n: [o] + [x.strip() for x in c.split(",") if x.strip()] for n, o, c in rows}
        diff = sorted(s for s in self.skills if got.get(s) != self.owners[s])
        self.assertEqual(diff, [], "catalog owner/consumers differ from SKILL.md owners")


if __name__ == "__main__":
    unittest.main()
