#!/usr/bin/env python3
"""tools/wgl_bridge.py — slots in kit; Oko only from a bound WGL tree."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import wgl_bridge as W  # noqa: E402


class Slots(unittest.TestCase):
    def test_slots_cover_allowlist_core(self):
        plugs = W.load_slots()["plugins"]
        for name in ("EnhancedInput", "PCG", "Niagara", "StateTree", "GameplayAbilities"):
            self.assertIn(name, plugs)
            self.assertIn("slot", plugs[name])
        self.assertTrue(plugs["EnhancedInput"]["prefixes"])
        self.assertEqual(set(plugs), W.allowlist())

    def test_slots_cli(self):
        self.assertEqual(W.main(["slots", "--plugin", "EnhancedInput"]), 0)


class Oko(unittest.TestCase):
    def test_off_allowlist_blocked(self):
        self.assertEqual(W.main(["oko", "--plugin", "UnrealMLAgents"]), 3)

    def test_oko_from_temp_tree(self):
        with tempfile.TemporaryDirectory() as t:
            oko = Path(t) / "Oko"
            oko.mkdir()
            (oko / "indeks.json").write_text(json.dumps({
                "wtyczki": [{"wtyczka": "EnhancedInput", "plik": "Oko/EnhancedInput.json", "liczba_funkcji": 1}]
            }), encoding="utf-8")
            (oko / "EnhancedInput.json").write_text(json.dumps({
                "schemat": "wgl_oko_wtyczki/1",
                "wtyczka": "EnhancedInput",
                "liczba_funkcji": 1,
                "funkcje": [{
                    "klasa": "UEnhancedInputComponent",
                    "funkcja": "GetBoundActionValue",
                    "plik": "EnhancedInputComponent.h",
                }],
            }), encoding="utf-8")
            with mock.patch.dict(os.environ, {"WGL_SZKOLENIE": t}):
                code, st = W.status()
                self.assertEqual(code, 0)
                self.assertIn("EnhancedInput", st["overlap_allowlist"])
                summary = W.oko_summary(t, "EnhancedInput", 5)
                self.assertEqual(summary["functions"][0]["function"], "GetBoundActionValue")
                self.assertEqual(W.main(["oko", "--plugin", "EnhancedInput", "--limit", "1"]), 0)

    def test_unbound_is_not_assessed(self):
        env = {k: v for k, v in os.environ.items() if k != "WGL_SZKOLENIE"}
        with tempfile.TemporaryDirectory() as t:
            with mock.patch.dict(os.environ, env, clear=True):
                with mock.patch("wgl_bridge.ROOT", Path(t)):
                    code, out = W.status()
        self.assertEqual(code, 3)
        self.assertFalse(out["configured"])

    def test_license_csv(self):
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / "rejestr_wtyczek_ai.csv").write_text(
                "nazwa;zrodlo;fab_url;licencja;ai_nauka;data_sprawdzenia\n"
                "Niagara;engine;;Epic;TAK;2026-12-05\n",
                encoding="utf-8",
            )
            row = W.license_row(t, "Niagara")
            self.assertEqual(row["ai_learn"], "TAK")
            with mock.patch.dict(os.environ, {"WGL_SZKOLENIE": t}):
                self.assertEqual(W.main(["license", "--plugin", "Niagara"]), 0)


class Sync(unittest.TestCase):
    def _tree(self, t):
        oko = Path(t) / "Oko"
        oko.mkdir()
        (oko / "indeks.json").write_text(json.dumps({
            "wtyczki": [
                {"wtyczka": "EnhancedInput", "plik": "Oko/EnhancedInput.json", "liczba_funkcji": 1},
                {"wtyczka": "SignificanceManager", "plik": "Oko/SignificanceManager.json", "liczba_funkcji": 1},
            ]
        }), encoding="utf-8")
        (oko / "EnhancedInput.json").write_text(json.dumps({
            "wtyczka": "EnhancedInput",
            "liczba_funkcji": 1,
            "prompt": "Polish prompt must not be copied",
            "funkcje": [{
                "nr": 1,
                "klasa": "UEnhancedInputComponent",
                "funkcja": "GetBoundActionValue",
                "plik": "EnhancedInputComponent.h",
                "gra": "Polish",
            }],
        }), encoding="utf-8")
        (Path(t) / "rejestr_wtyczek_ai.csv").write_text(
            "nazwa;zrodlo;fab_url;licencja;ai_nauka;data_sprawdzenia;uwagi\n"
            "EnhancedInput;engine;;Epic;TAK;2026-12-05;\n",
            encoding="utf-8",
        )

    def test_sync_allowlist_only_then_snapshot_read(self):
        with tempfile.TemporaryDirectory() as t:
            wgl = Path(t) / "wgl"
            kit = Path(t) / "kit"
            wgl.mkdir()
            kit.mkdir()
            self._tree(str(wgl))
            with mock.patch.dict(os.environ, {"WGL_SZKOLENIE": str(wgl)}):
                code, report = W.sync(kit)
            self.assertEqual(code, 0)
            self.assertIn("EnhancedInput", report["oko_plugins"])
            self.assertNotIn("SignificanceManager", report["oko_plugins"])
            card = json.loads((kit / "production" / "wgl-sync" / "oko" / "EnhancedInput.json").read_text(encoding="utf-8"))
            self.assertNotIn("prompt", card)
            self.assertEqual(card["functions"][0]["function"], "GetBoundActionValue")
            env = {k: v for k, v in os.environ.items() if k != "WGL_SZKOLENIE"}
            with mock.patch.dict(os.environ, env, clear=True):
                summary = W.oko_summary(None, "EnhancedInput", 5, kit)
                row = W.license_row(None, "EnhancedInput", kit)
                st_code, st = W.status(kit)
            self.assertEqual(summary["function_count"], 1)
            self.assertEqual(row["ai_learn"], "TAK")
            self.assertEqual(st_code, 0)
            self.assertTrue(st["snapshot"])

    def test_dry_run_writes_nothing(self):
        with tempfile.TemporaryDirectory() as t:
            wgl = Path(t) / "wgl"
            kit = Path(t) / "kit"
            wgl.mkdir()
            kit.mkdir()
            self._tree(str(wgl))
            with mock.patch.dict(os.environ, {"WGL_SZKOLENIE": str(wgl)}):
                code, report = W.sync(kit, dry_run=True)
            self.assertEqual(code, 0)
            self.assertTrue(report["dry_run"])
            self.assertFalse((kit / "production" / "wgl-sync" / "manifest.json").is_file())


if __name__ == "__main__":
    unittest.main()
