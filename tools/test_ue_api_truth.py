#!/usr/bin/env python3
"""tools/ue_api_truth.py and ue_mcp_readonly.py — no engine."""
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import ue_api_truth as T  # noqa: E402
import ue_mcp_readonly as M  # noqa: E402
import skill_index as SI  # noqa: E402
import ue_run as R  # noqa: E402


def call_run(*argv):
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = R.main(["--json"] + list(argv))
    return code, json.loads(buf.getvalue())


class Sentinel(unittest.TestCase):
    def test_extracts_last_json(self):
        log = "noise\nCCGS_TRUTH_JSON:{\"schema\":\"x\"}\nLogPython: CCGS_TRUTH_JSON:{\"schema\":\"ccgs.python_truth/1\",\"modules\":{\"unreal\":true}}\n"
        found = T.extract_truth(log)
        self.assertEqual(found["schema"], "ccgs.python_truth/1")
        self.assertTrue(found["modules"]["unreal"])

    def test_probe_script_outside_unreal(self):
        sys.path.insert(0, str(HERE))
        import ccgs_probe_python_truth as P
        out = P.probe()
        self.assertIn("unreal", out["missing_modules"])
        buf = io.StringIO()
        with redirect_stdout(buf):
            P.main()
        self.assertIn(T.SENTINEL, buf.getvalue())
        self.assertIsNotNone(T.extract_truth(buf.getvalue()))


class Pins(unittest.TestCase):
    def test_user_pin_and_hash_mismatch(self):
        with tempfile.TemporaryDirectory() as d:
            pins = Path(d) / "script-pins.json"
            script = ROOT / "tools" / "ccgs_probe_python_truth.py"
            r = T.pin_script(script, "tools-programmer", pins)
            self.assertFalse(r["ok"])
            r = T.pin_script(script, "user", pins)
            self.assertTrue(r["ok"])
            self.assertEqual(T.check_pin(script, pins)["reason"], "PINNED")
            data = json.loads(pins.read_text(encoding="utf-8"))
            data["pins"][0]["sha256"] = "0" * 64
            pins.write_text(json.dumps(data), encoding="utf-8")
            bad = T.check_pin(script, pins)
            self.assertEqual(bad["reason"], "S020_HASH_MISMATCH")
            hint = T.pin_owner_hint(bad)
            self.assertIn("hash drifted", hint)
            self.assertIn(bad["sha256"], hint)
            self.assertIn("0" * 64, hint)
            self.assertIn("pin --script", hint)
            self.assertIn("--by user", hint)

    def test_outside_sandbox(self):
        with tempfile.NamedTemporaryFile(suffix=".py", delete=False) as f:
            f.write(b"print(1)\n")
            name = f.name
        try:
            r = T.check_pin(name)
            self.assertEqual(r["reason"], "PATH_OUTSIDE_SANDBOX")
        finally:
            os.remove(name)


class Merge(unittest.TestCase):
    def test_partial_without_python_or_mcp(self):
        host = T.collect_host(None, "5.7", ROOT / "project.yaml")
        t = T.merge_truth("5.7", None, None, host, None)
        self.assertEqual(t["confidence"], "partial")
        self.assertIn("python_api", t["missing_sources"])
        self.assertIn("mcp_toolsets", t["missing_sources"])
        self.assertIn("cpp_symbols", t["missing_sources"])
        self.assertTrue(t["allowlist"])
        h1 = t["truth_hash"]
        t["built_at"] = 0
        t["truth_hash"] = T.truth_hash(t)
        self.assertEqual(h1, t["truth_hash"])

    def test_hash_ignores_log_paths(self):
        a = T.merge_truth("5.8", {"modules": {"unreal": True}, "engine_version": "5.8.4"}, {"mcp_toolsets": {"A": {}}}, {"plugins": {"X": {"enabled": True}}}, {"present": {"UE_LOG": True}})
        b = dict(a)
        b["sources"] = {"mcp_toolsets": {"status": "ok", "log": "C:/tmp/x.log"}, "python_api": {"status": "ok"}, "host_plugins": {"status": "ok"}, "cpp_symbols": {"status": "ok"}}
        self.assertEqual(T.truth_hash(a), T.truth_hash(b))
        self.assertEqual(a["confidence"], "full")


class GrepCpp(unittest.TestCase):
    def test_capped_tree(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "Engine" / "Source"
            src.mkdir(parents=True)
            (src / "Log.h").write_text("#define UE_LOG(Cat, V, Fmt, ...)\n#define UE_LOGFMT\n", encoding="utf-8")
            (src / "CoreDelegates.h").write_text("GetOnPostEngineInit();\n", encoding="utf-8")
            (src / "TargetRules.cs").write_text("enum BuildSettingsVersion { V6 }\n", encoding="utf-8")
            out = T.grep_cpp(d)
            self.assertTrue(out["present"]["UE_LOG"])
            self.assertTrue(out["present"]["UE_LOGFMT"])
            self.assertTrue(out["present"]["GetOnPostEngineInit"])
            self.assertTrue(out["present"]["BuildSettingsVersion"])


class Gate(unittest.TestCase):
    def test_mcp_skill_unsupported_on_5_7(self):
        truth = {"missing_sources": ["mcp_toolsets"]}
        st = T.gate_status("ue-unreal-mcp", pin="5.7", truth=truth)
        self.assertEqual(st, "UNSUPPORTED")

    def test_python_kind_degraded_without_python_api(self):
        truth = {"missing_sources": ["python_api"]}
        st = T.gate_status("ue-pie-python", pin="5.8", truth=truth)
        self.assertEqual(st, "DEGRADED")

    def test_gate_cli_keeps_default_index_output(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = SI.main(["Import FBX through Interchange"])
        self.assertEqual(code, 0)
        self.assertNotIn("\t", buf.getvalue().splitlines()[0])


class McpGuard(unittest.TestCase):
    def test_unknown_meta(self):
        with self.assertRaises(M.Denied) as ctx:
            M.authorize("execute_python")
        self.assertEqual(ctx.exception.reason, "FAIL_CLOSED_UNKNOWN_TOOL")

    def test_describe_allowed(self):
        self.assertEqual(M.authorize("describe_toolset")["decision"], "ALLOW")

    def test_inner_execute_denied(self):
        with self.assertRaises(M.Denied) as ctx:
            M.authorize("call_tool", "Python", "execute_tool_script")
        self.assertEqual(ctx.exception.reason, "FAIL_CLOSED_DENIED_TOOL")

    def test_inner_must_be_described(self):
        with self.assertRaises(M.Denied) as ctx:
            M.authorize("call_tool", "Asset", "GetFoo", described=["GetBar"])
        self.assertEqual(ctx.exception.reason, "FAIL_CLOSED_UNKNOWN_TOOL")

    def test_jsonrpc_http_200_shape(self):
        body = M.jsonrpc_error("FAIL_CLOSED_UNKNOWN_TOOL", {"tool": "x"})
        self.assertEqual(body["error"]["code"], -32001)


class UeRunPin(unittest.TestCase):
    def test_unpinned_python_is_env_blocked(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t) / "UE_5.7"
            (root / "Engine" / "Build").mkdir(parents=True)
            (root / "Engine" / "Build" / "Build.version").write_text(
                json.dumps({"MajorVersion": 5, "MinorVersion": 7, "PatchVersion": 4}), encoding="utf-8")
            up = Path(t) / "G" / "G.uproject"
            up.parent.mkdir()
            up.write_text(json.dumps({"FileVersion": 3, "EngineAssociation": "5.7"}), encoding="utf-8")
            script = ROOT / "tools" / "ccgs_probe_python_truth.py"
            code, out = call_run("python", "--engine", "5.7", "--ue-root", str(root),
                                 "--uproject", str(up), "--script", str(script))
            self.assertEqual(code, 3, out)
            self.assertEqual(out["verdict"], "ENV_BLOCKED")
            self.assertIn("not pinned", out["message"])

    def test_dry_run_skips_pin(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t) / "E"
            up = Path(t) / "P" / "P.uproject"
            code, out = call_run("python", "--engine", "5.7", "--ue-root", str(root),
                                 "--uproject", str(up), "--script", "s.py", "--dry-run")
            self.assertEqual(code, 0, out)
            self.assertEqual(out["verdict"], "DRY_RUN")


if __name__ == "__main__":
    unittest.main()
