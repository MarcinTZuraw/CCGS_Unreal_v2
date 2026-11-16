#!/usr/bin/env python3
"""ue_api_anchor_check.py on fake engine/skill trees (no UE needed)."""
import contextlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ue_api_anchor_check as tool  # noqa: E402


class AnchorCheck(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="anchor ")
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        src = self.base / "UE" / "Engine" / "Plugins" / "Runtime" / "StateTree" / "Source"
        src.mkdir(parents=True)
        (src / "StateTreeComponent.h").write_text("class UStateTreeComponent : public UBrainComponent {};\nstruct FStateTreeTaskBase {};\n")
        (self.base / "UE" / "Engine" / "Source").mkdir(parents=True)
        sk = self.base / "skills" / "ue-demo"
        (sk / "references").mkdir(parents=True)
        (sk / "SKILL.md").write_text("Use `UStateTreeComponent` and `TArray`.\n```cpp\nFStateTreeTaskBase X; UMadeUpThing Y;\n```\n")
        (sk / "references" / "more.md").write_text("`FNotInEngine`\n")
        self.env = patch.dict(os.environ, {}, clear=True)
        self.env.start()
        self.addCleanup(self.env.stop)

    def run_tool(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = tool.main(list(args))
        return rc, json.loads(out.getvalue())

    def test_reports_missing_identifiers_only(self):
        rc, out = self.run_tool("--ue-root", str(self.base / "UE"), "--skills-dir", str(self.base / "skills"),
                                "--config", str(self.base / "none.yaml"))
        self.assertEqual(rc, 0)
        demo = out["skills"]["ue-demo"]
        self.assertEqual(demo["checked"], 4)
        self.assertEqual(demo["missing"], ["FNotInEngine", "UMadeUpThing"])

    def test_no_engine_is_not_assessed(self):
        rc, out = self.run_tool("--skills-dir", str(self.base / "skills"), "--config", str(self.base / "none.yaml"))
        self.assertEqual(rc, 3)
        self.assertEqual(out["verdict"], "NOT ASSESSED")

    def test_unknown_skill_is_usage(self):
        rc, _ = self.run_tool("--ue-root", str(self.base / "UE"), "--skills-dir", str(self.base / "skills"), "--skill", "ue-nope")
        self.assertEqual(rc, 2)


if __name__ == "__main__":
    unittest.main()
