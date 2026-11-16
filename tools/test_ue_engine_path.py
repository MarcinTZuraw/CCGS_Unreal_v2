#!/usr/bin/env python3
"""engine.version -> installed engine binding (ue_engine_path.py, ue_cmd_common resolver). Fake trees only, no UE."""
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
import ue_cmd_common as common  # noqa: E402
import ue_engine_path as tool  # noqa: E402


def fake_engine(base, version):
    major, minor, patch_ = (int(x) for x in version.split("."))
    root = base / ("UE_%d.%d" % (major, minor))
    (root / "Engine/Build").mkdir(parents=True)
    (root / "Engine/Build/Build.version").write_text(json.dumps(
        {"MajorVersion": major, "MinorVersion": minor, "PatchVersion": patch_}), encoding="utf-8")
    exe = root / "Engine/Binaries/Win64/UnrealEditor-Cmd.exe"
    exe.parent.mkdir(parents=True)
    exe.touch()
    return root


class EngineBinding(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="ue engine ")
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.e57 = fake_engine(self.base, "5.7.4")
        self.e58 = fake_engine(self.base, "5.8.4")
        self.env = patch.dict(os.environ, {}, clear=True)
        self.env.start()
        self.addCleanup(self.env.stop)

    def config(self, version, local=None):
        cfg = self.base / "project.yaml"
        cfg.write_text('engine:\n  name: Unreal\n  version: "%s"   # pin\n  language: C++\n' % version, encoding="utf-8")
        if local is not None:
            (self.base / "project.local.yaml").write_text(local, encoding="utf-8")
        return cfg

    def local_both(self):
        return "engine:\n  path_5_7: '%s'\n  path_5_8: '%s'\n" % (self.e57.as_posix(), self.e58.as_posix())

    def run_tool(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = tool.main(list(args))
        return rc, json.loads(out.getvalue())

    def test_version_selects_matching_install_from_local_yaml(self):
        for version, root in (("5.7", self.e57), ("5.8", self.e58)):
            with self.subTest(version=version):
                cfg = self.config(version, self.local_both())
                self.assertEqual(common.resolve_engine_root(None, cfg), Path(root.as_posix()))
                rc, out = self.run_tool("--config", str(cfg))
                self.assertEqual(rc, 0, out)
                self.assertEqual(out["engine_build"], version + ".4")

    def test_per_pin_env_beats_local_and_ue_root_beats_all(self):
        cfg = self.config("5.8", self.local_both())
        with patch.dict(os.environ, {"UE_ROOT_5_8": str(self.e58)}):
            self.assertEqual(common.resolve_engine_root(None, cfg), self.e58)
        with patch.dict(os.environ, {"UE_ROOT": str(self.e57)}):
            rc, out = self.run_tool("--config", str(cfg))
        self.assertEqual(rc, 3)
        self.assertIn("5.7.4", out["message"])

    def test_no_engine_is_not_assessed_not_guessed(self):
        rc, out = self.run_tool("--config", str(self.config("5.7")))
        self.assertEqual(rc, 3)
        self.assertEqual(out["verdict"], "NOT ASSESSED")
        self.assertIn("UE_ROOT_5_7", out["message"])

    def test_uproject_association_must_match(self):
        cfg = self.config("5.7", self.local_both())
        up = self.base / "Game.uproject"
        for assoc, rc_expected in (("5.7", 0), ("5.8", 3), ("{0A1B2C3D-0000-0000-0000-000000000000}", 0)):
            with self.subTest(assoc=assoc):
                up.write_text(json.dumps({"FileVersion": 3, "EngineAssociation": assoc}), encoding="utf-8")
                rc, out = self.run_tool("--config", str(cfg), "--uproject", str(up))
                self.assertEqual(rc, rc_expected, out)

    def test_unsupported_version_and_bad_uproject(self):
        rc, out = self.run_tool("--config", str(self.config("5.6")))
        self.assertEqual(rc, 3)
        rc, out = self.run_tool("--config", str(self.config("5.7")), "--uproject", str(self.base / "missing.uproject"))
        self.assertEqual(rc, 2)

    def test_execute_refuses_engine_that_does_not_match_pin(self):
        import argparse
        cfg = self.config("5.8")
        up = self.base / "Game.uproject"
        up.write_text("{}", encoding="utf-8")
        args = argparse.Namespace(uproject=str(up), allow_project=str(up), ue_root=str(self.e57),
                                  log_dir=str(self.base / "logs"), timeout=1, dry_run=True)
        result = common.execute(args, "DataValidation", cfg)
        self.assertEqual(result["exit_code"], 3)
        self.assertIn("engine install is 5.7.4", result["message"])
        args.ue_root = str(self.e58)
        result = common.execute(args, "DataValidation", cfg)
        self.assertEqual(result["exit_code"], 0, result["message"])
        self.assertEqual(result["engine_build"], "5.8.4")


if __name__ == "__main__":
    unittest.main()
