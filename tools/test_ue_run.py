#!/usr/bin/env python3
"""tools/ue_run.py: version-aware project template, command preparation, diagnosis. No engine needed."""
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ue_run as R  # noqa: E402


def call(*argv):
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = R.main(["--json"] + list(argv))
    return code, json.loads(buf.getvalue())


def fake_engine(base, version):
    root = Path(base) / ("UE_" + version)
    (root / "Engine" / "Build").mkdir(parents=True)
    major, minor = version.split(".")
    (root / "Engine" / "Build" / "Build.version").write_text(json.dumps(
        {"MajorVersion": int(major), "MinorVersion": int(minor), "PatchVersion": 4}), encoding="utf-8")
    return root


class NewProject(unittest.TestCase):
    def test_target_settings_follow_the_pin(self):
        for v, bs, io_ in (("5.7", "V6", "Unreal5_7"), ("5.8", "V7", "Unreal5_8")):
            with tempfile.TemporaryDirectory() as t:
                d = Path(t) / "G"
                code, out = call("new", "--name", "Gra", "--dir", str(d), "--engine", v)
                self.assertEqual(code, 0, out)
                for tgt in ("Gra.Target.cs", "GraEditor.Target.cs"):
                    txt = (d / "Source" / tgt).read_text(encoding="utf-8")
                    self.assertIn("BuildSettingsVersion.%s;" % bs, txt)
                    self.assertIn("EngineIncludeOrderVersion.%s;" % io_, txt)
                up = json.loads((d / "Gra.uproject").read_text(encoding="utf-8"))
                self.assertEqual(up["EngineAssociation"], v)
                self.assertTrue((d / "Source" / "Gra" / "Private" / "Tests" / "GraScoreTest.cpp").is_file())
                lvl = (d / "Scripts" / "ccgs_make_start_level.py").read_text(encoding="utf-8")
                for s in ("unreal.GraScoreActor", "BlueprintFactory", "compile_blueprint", "new_level", "save_current_level", "quit_editor"):
                    self.assertIn(s, lvl)
                compile(lvl, "level", "exec")
                self.assertIn("GameDefaultMap", (d / "Config" / "DefaultEngine.ini").read_text(encoding="utf-8"))

    def test_refuses_non_empty_dir_and_bad_name(self):
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / "x.txt").write_text("keep", encoding="utf-8")
            code, out = call("new", "--name", "Gra", "--dir", t, "--engine", "5.7")
            self.assertEqual(code, 1)
            self.assertEqual((Path(t) / "x.txt").read_text(encoding="utf-8"), "keep")
            code, _ = call("new", "--name", "9bad", "--dir", str(Path(t) / "n"), "--engine", "5.7")
            self.assertEqual(code, 2)

    def test_refuses_project_inside_the_kit(self):
        code, _ = call("new", "--name", "Gra", "--dir", os.path.join(R.ROOT, "tmp_game_should_not_exist"), "--engine", "5.8")
        self.assertEqual(code, 2)
        self.assertFalse(os.path.exists(os.path.join(R.ROOT, "tmp_game_should_not_exist")))


class Commands(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.addCleanup(self.t.cleanup)
        self.up = Path(self.t.name) / "P" / "P.uproject"

    def test_build_package_python_launch_dry_run(self):
        root = str(Path(self.t.name) / "E")
        code, out = call("build", "--engine", "5.8", "--ue-root", root, "--uproject", str(self.up), "--dry-run")
        self.assertEqual(code, 0)
        cmd = out["data"]["command"]
        self.assertTrue(cmd[0].endswith("Build.bat"))
        self.assertIn("PEditor", cmd)
        code, out = call("package", "--engine", "5.7", "--ue-root", root, "--uproject", str(self.up), "--out", "o", "--dry-run")
        cmd = out["data"]["command"]
        for f in ("BuildCookRun", "-cook", "-stage", "-pak", "-archive", "-unattended"):
            self.assertIn(f, cmd)
        code, out = call("python", "--engine", "5.7", "--ue-root", root, "--uproject", str(self.up), "--script", "s.py", "--dry-run")
        cmd = out["data"]["command"]
        for f in ("-RenderOffScreen", "-muteaudio", "-unattended"):
            self.assertIn(f, cmd)
        self.assertFalse(any(x.lower() == "-nullrhi" for x in cmd))
        code, out = call("shot", "--engine", "5.8", "--ue-root", root, "--uproject", str(self.up), "--map", "/Game/Maps/L", "--dry-run")
        cmd = out["data"]["command"]
        for f in ("-game", "-RenderOffScreen", "-muteaudio", "-ExecCmds=HighResShot 1280x720", "/Game/Maps/L"):
            self.assertIn(f, cmd)
        code, out = call("launch", "--archive", self.t.name, "--seconds", "90", "--dry-run")
        for f in ("-log", "-RenderOffScreen", "-muteaudio"):
            self.assertIn(f, out["data"]["command"])
        self.assertTrue(any(x.startswith("-abslog=") for x in out["data"]["command"]))
        self.assertEqual(out["data"]["timeout_s"], 90)

    def test_engine_pin_mismatch_is_env_blocked(self):
        root = fake_engine(self.t.name, "5.8")
        self.up.parent.mkdir(parents=True)
        self.up.write_text(json.dumps({"FileVersion": 3, "EngineAssociation": "5.7"}), encoding="utf-8")
        code, out = call("build", "--engine", "5.7", "--ue-root", str(root), "--uproject", str(self.up))
        self.assertEqual(code, 3)
        self.assertEqual(out["verdict"], "ENV_BLOCKED")

    def test_missing_engine_root_is_env_blocked(self):
        env = {k: os.environ.pop(k) for k in list(os.environ) if k.startswith("UE_ROOT")}
        self.addCleanup(os.environ.update, env)
        code, out = call("build", "--engine", "5.7", "--uproject", str(self.up), "--dry-run")
        # project.local.yaml may define engine.path_5_7 on a developer machine; then the dry run is prepared.
        self.assertIn(code, (0, 3))

    def test_nullrhi_is_refused(self):
        class A:
            dry_run = True
        with self.assertRaises(R.Stop):
            R.run(A(), ["x", "-nullrhi"], Path(self.t.name) / "l.log")


class AaaSkeleton(unittest.TestCase):
    def test_new_aaa_with_genre(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t) / "G"
            code, out = call("new", "--template", "aaa", "--name", "Gra", "--dir", str(d), "--engine", "5.8",
                             "--genre", "racing")
            self.assertEqual(code, 0, out)
            self.assertIn("default racing", out["message"])
            import ue_aaa_template as A
            spec = A.parse_effects(A.EFFECTS_SPEC.read_text(encoding="utf-8")) if A.EFFECTS_SPEC.is_file() else None
            if spec is not None:
                self.assertEqual(out["data"]["matrix"]["events"], len(spec["events"]))
            self.assertGreater(out["data"]["matrix"]["events"], 0)
            self.assertEqual(out["data"]["matrix"]["hybrid_problems"], 0)
            up = json.loads((d / "Gra.uproject").read_text(encoding="utf-8"))
            self.assertEqual(up["EngineAssociation"], "5.8")
            plug = json.loads((d / "Plugins" / "GameFeatures" / "GenreRacing" / "GenreRacing.uplugin").read_text(encoding="utf-8"))
            self.assertEqual(plug["BuiltInInitialFeatureState"], "Active")
            self.assertIn("BuildSettingsVersion.V7;", (d / "Source" / "Gra.Target.cs").read_text(encoding="utf-8"))
            self.assertTrue((d / "README_START.md").is_file())
            self.assertTrue((d / "08_gatunek_genre.bat").is_file())
            code, out = call("new", "--template", "aaa", "--name", "Gra", "--dir", str(Path(t) / "H"), "--engine", "5.7",
                             "--genre", "no_such_genre")
            self.assertEqual(code, 2)
            self.assertFalse((Path(t) / "H").exists())
            if "moba_online" in A.PRESETS:
                code, out = call("new", "--template", "aaa", "--name", "Gra", "--dir", str(Path(t) / "P"),
                                 "--engine", "5.7", "--preset", "moba_online", "--dry-run")
                self.assertEqual(code, 0, out)
                self.assertEqual(out["data"]["preset"], "moba_online")
                self.assertEqual(out["data"]["active_modifiers"], A.PRESETS["moba_online"]["modifiers"])
            for extra in (["--mod", "no_such_modifier"], ["--preset", "no_such_preset"]):
                code, out = call("new", "--template", "aaa", "--name", "Gra", "--dir", str(Path(t) / "I"), "--engine", "5.7",
                                 *extra)
                self.assertEqual(code, 2, extra)
                self.assertFalse((Path(t) / "I").exists())

    def test_genres_lists_the_catalogue_and_scaffolds_outside_the_kit(self):
        code, out = call("genres")
        self.assertEqual(code, 0, out)
        rows = out["data"]["rows"]
        self.assertEqual([r["id"] for r in rows if r["kind"] == "genre"], out["data"]["genres"])
        self.assertTrue(all(r["plugin"].startswith("Genre" if r["kind"] == "genre" else "Mod") for r in rows))
        code, out = call("genres", "--scaffold-into", str(Path(__file__).resolve().parent / "x_scaffold"))
        self.assertEqual(code, 2)
        with tempfile.TemporaryDirectory() as t:
            code, out = call("genres", "--scaffold-into", t)
            self.assertEqual(code, 0, out)
            self.assertEqual(len(out["data"]["written"]), len([p for p in Path(t).rglob("*") if p.is_file()]))

    def test_build_dry_run_names_the_genre_sync(self):
        with tempfile.TemporaryDirectory() as t:
            up = Path(t) / "P" / "P.uproject"
            (up.parent / "Scripts").mkdir(parents=True)
            (up.parent / "Scripts" / "ccgs_genre.py").write_text("", encoding="utf-8")
            code, out = call("build", "--engine", "5.7", "--ue-root", str(Path(t) / "E"), "--uproject", str(up), "--dry-run")
            self.assertEqual(code, 0)
            self.assertTrue(out["data"]["genre_sync"].endswith("ccgs_genre.py"))

    def test_fx_import_needs_a_game_project(self):
        with tempfile.TemporaryDirectory() as t:
            m = Path(t) / "m.csv"
            m.write_text("sciezka\n", encoding="utf-8")
            code, out = call("fx-import", "--manifest", str(m), "--uproject", os.path.join(R.ROOT, "x.uproject"), "--dry-run")
            self.assertNotEqual(code, 0)
            err = io.StringIO()
            try:
                with redirect_stdout(io.StringIO()), redirect_stderr(err):
                    rc = R.main(["fx-import", "--uproject", "x.uproject"])
            except SystemExit as e:
                rc = e.code
            self.assertEqual(rc, 2)  # --manifest is required


class VersionResolution(unittest.TestCase):
    def test_uproject_association_wins_over_kit_pin(self):
        """Kit project.yaml says 5.7; a 5.8 .uproject passed explicitly must resolve to 5.8, not ENV_BLOCKED."""
        with tempfile.TemporaryDirectory() as t:
            code, _ = call("new", "--name", "Gra", "--dir", str(Path(t) / "G"), "--engine", "5.8")
            self.assertEqual(code, 0)
            root = fake_engine(t, "5.8")
            import argparse
            from unittest import mock
            a = argparse.Namespace(engine=None, uproject=str(Path(t) / "G" / "Gra.uproject"), ue_root=str(root), dry_run=False)
            with mock.patch.object(R.common, "engine_version", return_value="5.7"):
                version, got_root, _up = R.prep(a)
            self.assertEqual((version, Path(got_root)), ("5.8", root))


class Diagnosis(unittest.TestCase):
    def test_rules_error_names_duplicates_and_fails(self):
        log = ("X.Build.cs(6,14): error CS0101: The namespace '<global namespace>' already contains a definition for 'Rodin'\n"
               "Result: Failed (RulesError)\n")
        verdict, code, msg = R.ubt_diagnosis(log)
        self.assertEqual((verdict, code), ("FAIL", 1))
        self.assertTrue(msg.startswith("UBT RulesError"))
        self.assertIn("Rodin", msg)

    def test_compile_error_is_fail(self):
        verdict, code, _ = R.ubt_diagnosis("Foo.cpp(1): error C2065: undeclared\nResult: Failed (OtherCompilationError)\n")
        self.assertEqual((verdict, code), ("FAIL", 1))


class Launch(unittest.TestCase):
    def run_with_log(self, text, rc=0):
        with tempfile.TemporaryDirectory() as t:
            exe = Path(t) / "G" / "Binaries" / "Win64" / "G.exe"
            exe.parent.mkdir(parents=True)
            exe.write_text("", encoding="utf-8")
            (Path(t) / "CCGS-launch.log").write_text(text, encoding="utf-8")

            class P:
                returncode = rc
            from unittest import mock
            with mock.patch.object(R.subprocess, "run", return_value=P()):
                return call("launch", "--archive", t)

    def test_needs_load_map_complete_and_no_error_lines(self):
        ok = "LogGlobalStatus: UEngine::LoadMap Load map complete /Game/Maps/L_Start\n"
        self.assertEqual(self.run_with_log(ok)[0], 0)
        self.assertEqual(self.run_with_log("LogLoad: LoadMap: /Game/Maps/L_Start\n")[0], 1)
        code, out = self.run_with_log(ok + "LogTemp: Error: something broke\n")
        self.assertEqual(code, 1)
        self.assertEqual(len(out["data"]["errors"]), 1)


class Mcp(unittest.TestCase):
    def test_entry_is_localhost_http_and_merges(self):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / ".mcp.json"
            f.write_text(json.dumps({"mcpServers": {"other": {"command": "x"}}}), encoding="utf-8")
            code, out = call("mcp", "--port", "8123", "--write", str(f))
            self.assertEqual(code, 0)
            data = json.loads(f.read_text(encoding="utf-8"))
            self.assertEqual(data["mcpServers"]["unreal-mcp"], {"type": "http", "url": "http://127.0.0.1:8123/mcp"})
            self.assertIn("other", data["mcpServers"])
            self.assertNotIn("token", f.read_text(encoding="utf-8").lower())
            code, _ = call("mcp", "--port", "80")
            self.assertEqual(code, 2)


class Chain(unittest.TestCase):
    def test_chain_dry_run_kit_then_build(self):
        with tempfile.TemporaryDirectory() as t:
            up = Path(t) / "P" / "P.uproject"
            root = str(Path(t) / "E")
            code, out = call(
                "chain", "--engine", "5.8", "--ue-root", root,
                "--uproject", str(up), "--dry-run", "--steps", "kit,build",
            )
            self.assertEqual(code, 0, out)
            names = [s["name"] for s in out["data"]["steps"]]
            self.assertEqual(names, ["kit", "build"])
            self.assertEqual(out["data"]["steps"][0]["verdict"], "DRY_RUN")


if __name__ == "__main__":
    unittest.main()
