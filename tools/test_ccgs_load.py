#!/usr/bin/env python3
"""tools/ccgs_load.py — overload and live-step cap without a real GPU."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ccgs_load as L  # noqa: E402


class Probe(unittest.TestCase):
    def test_ok_with_injected_headroom(self):
        with tempfile.TemporaryDirectory() as t:
            code, out = L.allow_work(t, sample_cpu=False, ram_percent=40, cpu_percent=20, gpu=None, live=[], unreal_processes=0)
        self.assertEqual(code, 0)
        self.assertEqual(out["verdict"], "OK")

    def test_ram_overload(self):
        with tempfile.TemporaryDirectory() as t:
            code, out = L.allow_work(t, sample_cpu=False, ram_percent=96, cpu_percent=10, gpu=None, live=[], unreal_processes=0)
        self.assertEqual(code, 3)
        self.assertEqual(out["verdict"], "OVERLOAD")

    def test_live_step_cap(self):
        live = [{"id": "a", "agent": "producer", "step": "x"}] * (L.MAX_LIVE + 2)
        with tempfile.TemporaryDirectory() as t:
            code, out = L.allow_work(t, sample_cpu=False, ram_percent=40, cpu_percent=10, gpu=None, live=live, unreal_processes=0)
        self.assertEqual(code, 3)
        self.assertEqual(out["verdict"], "OVERLOAD")

    def test_reads_in_progress_checkpoints(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t) / "production" / "checkpoints"
            d.mkdir(parents=True)
            (d / "task-one.json").write_text(json.dumps({
                "id": "task-one",
                "agent": "gameplay-programmer",
                "status": "open",
                "steps": [{"n": 1, "title": "cook", "status": "in-progress"}],
            }), encoding="utf-8")
            held = L.live_steps(t)
        self.assertEqual(len(held), 1)
        self.assertEqual(held[0]["agent"], "gameplay-programmer")

    def test_sim_file_overrides_ram(self):
        with tempfile.TemporaryDirectory() as t:
            L.write_sim(t, 90, 90, "90%", active=True)
            code, out = L.allow_work(t, sample_cpu=False, gpu=None, live=[], unreal_processes=0)
            self.assertEqual(out["ram_percent"], 90)
            self.assertEqual(out["verdict"], "DEGRADED")
            self.assertEqual(code, 0)
            L.write_sim(t, 96, 96, "over", active=True)
            code, out = L.allow_work(t, sample_cpu=False, gpu=None, live=[], unreal_processes=0)
        self.assertEqual(code, 3)
        self.assertEqual(out["verdict"], "OVERLOAD")

    def test_heartbeat_file(self):
        env = dict(os.environ)
        env["CCGS_LOAD_SKIP_CPU"] = "1"
        with tempfile.TemporaryDirectory() as t:
            old = os.environ.get("CCGS_LOAD_SKIP_CPU")
            os.environ["CCGS_LOAD_SKIP_CPU"] = "1"
            os.environ["CCGS_LOAD_SKIP_HOST"] = "1"
            try:
                data = L.write_heartbeat(t)
            finally:
                os.environ.pop("CCGS_LOAD_SKIP_CPU", None)
                os.environ.pop("CCGS_LOAD_SKIP_HOST", None)
                if old is not None:
                    os.environ["CCGS_LOAD_SKIP_CPU"] = old
            self.assertTrue((Path(t) / "production" / "session-state" / "health.json").is_file())
            self.assertIn("verdict", data)


if __name__ == "__main__":
    unittest.main()
