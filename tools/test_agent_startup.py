"""Every agent file carries the startup hook (scenario first, stage on every step, proposals only, approvals by
leads / chains, final sign-off by the author). Stdlib only."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AGENTS = ROOT / ".claude" / "agents"
RULE = ROOT / ".claude" / "rules" / "agent-startup.md"
DATA = ROOT / ".claude" / "docs" / "scenario" / "scenario-pipeline.yaml"
# Agent files held under another agent's live lock when the hook was added; remove an id once its file has the hook.
PENDING_LOCKED = set()


def pipeline():
    return json.loads("\n".join(l for l in DATA.read_text(encoding="utf-8").splitlines() if not l.lstrip().startswith("#")))


def hook(text):
    m = re.search(r"<!-- startup-hook -->\n(.*?)\n<!-- /startup-hook -->", text, re.S)
    return m.group(1) if m else None


class AgentStartup(unittest.TestCase):
    def test_rule_file(self):
        t = RULE.read_text(encoding="utf-8")
        for s in ("team.py owner brief", "team.py scenario check", "team.py milestone list", "author-scenario.md", "--stage",
                  "proposals/scenario/", "milestone approve", "human author", "NOT ASSESSED",
                  "td_launch.py allow-start", "technical-director", "ccgs_load.py"):
            self.assertIn(s, t)

    def test_every_agent_has_the_hook(self):
        d = pipeline()
        dept = {m: x["id"] for x in d["departments"] for m in x["members"]}
        leads = {x["lead"]: x["id"] for x in d["departments"]}
        files = sorted(AGENTS.glob("*.md"))
        self.assertEqual(len(files), 39)
        for p in files:
            aid = p.stem
            h = hook(p.read_text(encoding="utf-8"))
            if aid in PENDING_LOCKED:
                self.assertIsNone(h, "%s has the hook now: remove it from PENDING_LOCKED" % aid)
                continue
            self.assertIsNotNone(h, "%s has no startup hook" % aid)
            self.assertEqual(p.read_text(encoding="utf-8").count("<!-- startup-hook -->"), 1, aid)
            for s in (".claude/rules/agent-startup.md", "python tools/team.py owner brief %s" % aid, "python tools/team.py scenario check",
                      "python tools/team.py milestone list", ".claude/rules/author-scenario.md",
                      "python tools/step.py begin <task> --agent %s" % aid, "--stage <stage-id>",
                      "production/team/%s/proposals/scenario/" % aid, "Only the human author gives the final sign-off"):
                self.assertIn(s, h, "%s: %s" % (aid, s))
            self.assertIn("department `%s`" % dept[aid], h, aid)
            if aid in leads:
                self.assertIn("milestone approve <criterion> --by %s" % aid, h, aid)

    def test_pending_list_only_names_real_agents(self):
        self.assertTrue(PENDING_LOCKED <= {p.stem for p in AGENTS.glob("*.md")})


if __name__ == "__main__":
    unittest.main()
