#!/usr/bin/env python3
"""Dispatch contract of tools/third_party_check.py --assets (the opt-in integration is applied in the tool itself).

Without --assets the legacy check runs on the selected root and its result is preserved; with --assets the exact,
explicit, non-blank --root goes to asset_provenance.main and the legacy check never runs.
"""
import io
import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asset_provenance  # noqa: E402
import third_party_check as tp  # noqa: E402


class DispatchContract(unittest.TestCase):
    def run_main(self, argv):
        with patch("sys.stdout", new=io.StringIO()), patch("sys.stderr", new=io.StringIO()):
            return tp.main(argv)

    def test_without_assets_legacy_result_and_call_are_preserved(self):
        for errs, wanted in (([], 0), (["missing licence"], 1)):
            with patch.object(tp, "check", return_value=errs) as check:
                self.assertEqual(self.run_main(["--root", "chosen-root"]), wanted)
                check.assert_called_once_with("chosen-root")

    def test_assets_flag_dispatches_exact_selected_root_not_legacy(self):
        with patch.object(tp, "check", side_effect=AssertionError("legacy branch executed")), \
                patch.object(asset_provenance, "main", return_value=3) as main:
            self.assertEqual(self.run_main(["--root", "chosen-root", "--assets"]), 3)
            main.assert_called_once_with(["--root", "chosen-root"])

    def test_assets_mode_does_not_inherit_legacy_default_or_blank_root(self):
        for argv in (["--assets"], ["--root", "", "--assets"], ["--root", "  ", "--assets"]):
            with self.subTest(argv=argv), patch.object(tp, "check", side_effect=AssertionError("legacy branch called")), \
                    patch.object(asset_provenance, "main", return_value=0) as main:
                self.assertEqual(self.run_main(argv), 2)
                main.assert_not_called()

    def test_similar_flag_does_not_change_legacy_default(self):
        with patch.object(tp, "check", return_value=["x"]) as check, \
                patch.object(asset_provenance, "main", side_effect=AssertionError("assets branch called")):
            self.assertEqual(self.run_main(["--assets-other"]), 1)
            check.assert_called_once_with(os.getcwd())


if __name__ == "__main__":
    unittest.main(verbosity=2)
