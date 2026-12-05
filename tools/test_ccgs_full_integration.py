#!/usr/bin/env python3
"""Full CCGS kit integration: compile, GUI, desk HTTP, load guard, WGL, TD.

Catches wiring errors across the surfaces added 2026-12-05. No Unreal Editor.
Run: python tools/test_ccgs_full_integration.py
"""
from __future__ import annotations

import ast
import json
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PY = sys.executable
sys.path.insert(0, str(HERE))

import ccgs_desk as D  # noqa: E402
import ccgs_load as L  # noqa: E402
import wgl_bridge as W  # noqa: E402
import td_launch as TD  # noqa: E402


def http_json(url, timeout=12):
    with urllib.request.urlopen(url, timeout=timeout) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


class CompileAndGui(unittest.TestCase):
    def test_every_tool_parses(self):
        bad = []
        for p in sorted((ROOT / "tools").glob("*.py")):
            try:
                ast.parse(p.read_text(encoding="utf-8"), filename=str(p))
            except SyntaxError as e:
                bad.append("%s:%s" % (p.name, e.lineno))
        self.assertEqual(bad, [])

    def test_gui_has_readiness_and_load_widgets(self):
        html = (ROOT / "studio-gui" / "index.html").read_text(encoding="utf-8")
        js = (ROOT / "studio-gui" / "app.js").read_text(encoding="utf-8")
        for token in ("studio-health", "wgl-sync", "td-state", "host-load", "wgl-meter", "menu-start"):
            self.assertIn(token, html, token)
        for token in ("/api/health", "/api/wgl", "/api/td-launch", "refreshReadiness", "OVERLOAD"):
            self.assertIn(token, js, token)
        r = subprocess.run(["node", "--check", str(ROOT / "studio-gui" / "app.js")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)


class DeskHttp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        D.Handler.kit = ROOT
        D.Handler.gui = ROOT / "studio-gui"
        D.Handler.stop_wd.set()
        D.Handler.cache = {"health": None, "at": 0.0}
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), D.Handler)
        cls.port = cls.httpd.server_address[1]
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = "http://127.0.0.1:%s" % cls.port

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()

    def test_index_and_apis(self):
        with urllib.request.urlopen(self.base + "/", timeout=8) as resp:
            html = resp.read().decode("utf-8", errors="replace")
        self.assertIn("Studio readiness", html)
        for path in ("/api/health", "/api/status", "/api/td-launch", "/api/wgl", "/api/vscode"):
            status, body = http_json(self.base + path)
            self.assertEqual(status, 200, path)
            self.assertIsInstance(body, dict, path)

    def test_health_sim_trips_overload(self):
        with tempfile.TemporaryDirectory() as t:
            kit = Path(t)
            L.write_sim(kit, 96, 96, "over", active=True)
            code, data = L.allow_work(kit, sample_cpu=False, gpu=None, live=[], unreal_processes=0)
            self.assertEqual(code, 3)
            self.assertEqual(data["verdict"], "OVERLOAD")
            L.write_sim(kit, 50, 50, "50%", active=True)
            code, data = L.allow_work(kit, sample_cpu=False, gpu=None, live=[], unreal_processes=0)
            self.assertEqual(code, 0)
            self.assertEqual(data["verdict"], "OK")


class CliSurface(unittest.TestCase):
    def test_wgl_and_td_and_load_cli(self):
        code, st = W.status(ROOT)
        self.assertIn(code, (0, 3))
        self.assertIn("message", st)
        data = TD.load(ROOT)
        self.assertIn("start_allowed", data)
        out = L.probe(ROOT, sample_cpu=False, gpu=None, unreal_processes=0)
        self.assertIn(out["verdict"], ("OK", "DEGRADED", "OVERLOAD", "STALL"))


class NestedKitTests(unittest.TestCase):
    def test_recent_kit_unittests(self):
        names = [
            "test_ccgs_load",
            "test_ccgs_desk",
            "test_wgl_bridge",
            "test_td_launch",
            "test_agent_startup",
            "test_kit_integration",
        ]
        failed = []
        for name in names:
            r = subprocess.run(
                [PY, str(ROOT / "tools" / (name + ".py"))],
                cwd=str(ROOT),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=120,
            )
            if r.returncode != 0:
                failed.append(name + "\n" + (r.stdout or "")[-400:] + (r.stderr or "")[-400:])
        self.assertEqual(failed, [])


if __name__ == "__main__":
    unittest.main()
