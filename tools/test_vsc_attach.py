#!/usr/bin/env python3
"""tools/vsc_attach.py — discover Code, workspace without engine paths, UBT argv."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import vsc_attach as V  # noqa: E402


class FindCode(unittest.TestCase):
    def test_missing_returns_none(self):
        env = {k: v for k, v in os.environ.items() if k not in ("VSCODE_EXE", "CCGS_VSCODE", "LOCALAPPDATA")}
        env["LOCALAPPDATA"] = str(Path(tempfile.gettempdir()) / "no-vscode-here")
        with mock.patch.dict(os.environ, env, clear=True):
            with mock.patch("vsc_attach.shutil.which", return_value=None):
                self.assertIsNone(V.find_code())

    def test_env_exe(self):
        with tempfile.TemporaryDirectory() as t:
            exe = Path(t) / "Code.exe"
            exe.write_text("", encoding="utf-8")
            self.assertEqual(V.find_code(extra=str(exe)), str(exe))


class Workspace(unittest.TestCase):
    def test_workspace_has_kit_not_engine_install(self):
        with tempfile.TemporaryDirectory() as t:
            kit = Path(t) / "kit"
            game = Path(t) / "game"
            kit.mkdir()
            game.mkdir()
            path = V.write_workspace(kit, game)
            self.assertEqual(path.name, "CCGS.local.code-workspace")
            data = json.loads(path.read_text(encoding="utf-8"))
            names = [f["name"] for f in data["folders"]]
            self.assertEqual(names, ["CCGS kit", "Game"])
            blob = path.read_text(encoding="utf-8")
            self.assertNotIn("Unreal Engine", blob)
            self.assertNotIn("Engine\\Binaries", blob)

    def test_tasks_call_kit_tools(self):
        with tempfile.TemporaryDirectory() as t:
            kit = Path(t)
            path = V.write_tasks(kit)
            text = path.read_text(encoding="utf-8")
            self.assertIn("tools/vsc_attach.py", text)
            self.assertIn("tools/ue_run.py", text)
            self.assertIn("--ue", json.dumps(V.TASKS))

    def test_ubt_argv_matches_skill(self):
        argv = V.ubt_argv(r"C:\UE_5.7", r"C:\Game\Game.uproject")
        self.assertEqual(argv[1], "-projectfiles")
        self.assertEqual(argv[2], "-VSCode")
        self.assertTrue(argv[3].startswith("-Project="))
        self.assertIn("-Game", argv)
        self.assertIn("-Engine", argv)
        self.assertTrue(argv[0].replace("\\", "/").endswith("UnrealBuildTool/UnrealBuildTool.exe"))

    def test_dry_run_does_not_open(self):
        with tempfile.TemporaryDirectory() as t:
            kit = Path(t)
            (kit / "project.yaml").write_text("engine:\n  version: \"5.7\"\n", encoding="utf-8")
            (kit / ".claude").mkdir()
            exe = kit / "Code.exe"
            exe.write_text("", encoding="utf-8")
            V.set_consent(kit, "yes", by="user")
            with mock.patch("vsc_attach.find_code", return_value=str(exe)):
                with mock.patch.object(V.ue_engine_path, "report", return_value={"verdict": "NOT ASSESSED"}):
                    with mock.patch("vsc_attach.subprocess.Popen") as popen:
                        code, out = V.attach(kit=str(kit), dry_run=True, open_editor=True)
            self.assertEqual(code, 0)
            popen.assert_not_called()
            self.assertIn("dry-run", out["message"])

    def test_no_open_writes_workspace(self):
        with tempfile.TemporaryDirectory() as t:
            kit = Path(t)
            (kit / "project.yaml").write_text("engine:\n  version: \"5.7\"\n", encoding="utf-8")
            (kit / ".claude").mkdir()
            exe = kit / "Code.exe"
            exe.write_text("", encoding="utf-8")
            V.set_consent(kit, "yes", by="user")
            with mock.patch("vsc_attach.find_code", return_value=str(exe)):
                with mock.patch.object(V.ue_engine_path, "report", return_value={"verdict": "NOT ASSESSED", "message": "no engine"}):
                    with mock.patch("vsc_attach.subprocess.Popen") as popen:
                        code, out = V.attach(kit=str(kit), open_editor=False)
            self.assertEqual(code, 0)
            popen.assert_not_called()
            self.assertTrue(Path(out["workspace"]).is_file())
            self.assertTrue((kit / ".vscode" / "tasks.json").is_file())

    def test_resolves_uproject_from_kit_local_yaml(self):
        with tempfile.TemporaryDirectory() as t:
            kit = Path(t) / "kit"
            game = Path(t) / "game"
            kit.mkdir()
            game.mkdir()
            up = game / "Gra.uproject"
            up.write_text("{}", encoding="utf-8")
            (kit / "project.yaml").write_text("engine:\n  version: \"5.7\"\n", encoding="utf-8")
            (kit / "project.local.yaml").write_text(
                "engine:\n  project_5_7: %s\n" % json.dumps(str(up)),
                encoding="utf-8",
            )
            found = V.resolve_uproject(kit)
            self.assertEqual(found, up)

    def test_ue_without_engine_is_not_ready(self):
        with tempfile.TemporaryDirectory() as t:
            kit = Path(t)
            (kit / "project.yaml").write_text("engine:\n  version: \"5.7\"\n", encoding="utf-8")
            (kit / ".claude").mkdir()
            exe = kit / "Code.exe"
            exe.write_text("", encoding="utf-8")
            V.set_consent(kit, "yes", by="user")
            with mock.patch("vsc_attach.find_code", return_value=str(exe)):
                with mock.patch.object(V.ue_engine_path, "report", return_value={"verdict": "NOT ASSESSED", "message": "no engine"}):
                    code, out = V.attach(kit=str(kit), ue=True, open_editor=False)
            self.assertEqual(code, 3)
            self.assertEqual(out["verdict"], "NOT_READY")


class Consent(unittest.TestCase):
    def test_unset_blocks_attach(self):
        with tempfile.TemporaryDirectory() as t:
            kit = Path(t)
            (kit / "project.yaml").write_text("engine:\n  version: \"5.7\"\n", encoding="utf-8")
            (kit / ".claude").mkdir()
            self.assertFalse(V.allowed(kit))
            code, out = V.attach(kit=str(kit), open_editor=False)
            self.assertEqual(code, 3)
            self.assertEqual(out["verdict"], "NEED_USER")

    def test_no_blocks_attach(self):
        with tempfile.TemporaryDirectory() as t:
            kit = Path(t)
            (kit / "project.yaml").write_text("engine:\n  version: \"5.7\"\n", encoding="utf-8")
            (kit / ".claude").mkdir()
            V.set_consent(kit, "no", by="user")
            self.assertFalse(V.allowed(kit))
            code, out = V.attach(kit=str(kit), dry_run=True)
            self.assertEqual(code, 3)
            self.assertEqual(out["consent"]["answer"], "no")

    def test_yes_allows_and_only_user_may_set(self):
        with tempfile.TemporaryDirectory() as t:
            kit = Path(t)
            (kit / "project.yaml").write_text("engine:\n  version: \"5.7\"\n", encoding="utf-8")
            (kit / ".claude").mkdir()
            with self.assertRaises(ValueError):
                V.set_consent(kit, "yes", by="producer")
            out = V.set_consent(kit, "yes", by="user")
            self.assertTrue(out["use"])
            self.assertEqual(out["approved_by"], "user")
            self.assertTrue(V.allowed(kit))

    def test_cli_allowed_exit(self):
        with tempfile.TemporaryDirectory() as t:
            kit = Path(t)
            (kit / "project.yaml").write_text("engine:\n  version: \"5.7\"\n", encoding="utf-8")
            self.assertEqual(V.main(["--root", str(kit), "--allowed"]), 3)
            V.set_consent(kit, "yes", by="user")
            self.assertEqual(V.main(["--root", str(kit), "--allowed"]), 0)


if __name__ == "__main__":
    unittest.main()
