#!/usr/bin/env python3
"""Own minimal dispatch stub: NOT execution of private third_party_check/tests."""
from pathlib import Path
import sys
import io
import unittest
from unittest.mock import patch

PATCH=Path(__file__).parent.parent/'patches/third-party-assets.patch'


class DispatchContract(unittest.TestCase):
    def stub(self):
        self.assertTrue(PATCH.exists(),'opt-in integration proposal not implemented')
        additions=[line[1:] for line in PATCH.read_text().splitlines() if line.startswith('+') and not line.startswith('+++')]
        # Only newly authored patch lines, not a private source copy.
        source='def dispatch(argv, root, legacy):\n'+'\n'.join(additions)+'\n    return legacy(root)\n'
        namespace={'sys':sys};exec(compile(source,'<synthetic patch dispatch stub>','exec'),namespace)
        return namespace['dispatch']
    def test_without_assets_legacy_result_and_call_are_preserved(self):
        dispatch=self.stub()
        for wanted in (0,1,2,3):
            calls=[]
            def legacy(root):calls.append(root);return wanted
            self.assertEqual(dispatch(['--root','chosen-root'],'chosen-root',legacy),wanted)
            self.assertEqual(calls,['chosen-root'])
    def test_assets_flag_dispatches_exact_selected_root_not_legacy(self):
        dispatch=self.stub()
        import asset_provenance
        with patch.object(asset_provenance,'main',return_value=3) as main:
            self.assertEqual(dispatch(['--root','chosen-root','--assets'],'chosen-root',lambda r:self.fail('legacy branch executed')),3)
            main.assert_called_once_with(['--root','chosen-root'])
    def test_assets_mode_does_not_inherit_legacy_default_or_blank_root(self):
        dispatch=self.stub()
        for argv,root in ((['--assets'],'cwd-default'),(['--root','','--assets'],''),(['--root','  ','--assets'],'  ')):
            with self.subTest(argv=argv),patch('sys.stderr',new=io.StringIO()):
                import asset_provenance
                with patch.object(asset_provenance,'main',return_value=0) as main:
                    self.assertEqual(dispatch(argv,root,lambda r:self.fail('legacy branch called')),2)
                    main.assert_not_called()
    def test_similar_flag_does_not_change_legacy_default(self):
        self.assertEqual(self.stub()(['--assets-other'],'chosen-root',lambda r:1),1)


if __name__=='__main__':unittest.main(verbosity=2)
