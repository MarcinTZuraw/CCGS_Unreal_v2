#!/usr/bin/env python3
"""Shared wrapper and record contracts; generated Linux executables are NOT UE."""
import argparse
import importlib.util
import os
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch
import test_ue_data_validation as dv_fixture

HERE=Path(__file__).parent
MODULE=HERE/'ue_cmd_common.py'


class Preflight(unittest.TestCase):
    def test_shared_module_exists(self):
        self.assertTrue(MODULE.exists(),'shared UE command boundary missing')


class CommonTests(unittest.TestCase):
    setUp=dv_fixture.GateTests.setUp
    @classmethod
    def setUpClass(cls):
        spec=importlib.util.spec_from_file_location('common_test',MODULE)
        cls.common=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.common)
    def namespace(self,**changes):
        values=dict(uproject=str(self.project),allow_project=str(self.project),ue_root=str(self.engine),
                    log_dir=str(self.root/'logs'),timeout=1,dry_run=False)
        values.update(changes);return argparse.Namespace(**values)
    def execute(self,**changes):
        return self.common.execute(self.namespace(**changes),'CompileAllBlueprints',self.root/'project.yaml')
    def test_command_dryrun_preparation_not_pass(self):
        with patch.object(self.common.subprocess,'run') as mocked:
            result=self.execute(dry_run=True)
        self.assertEqual(result['exit_code'],0)
        self.assertEqual(result['state'],'DRY_RUN')
        self.assertIn('-run=CompileAllBlueprints',result['command'])
        self.assertEqual(result['command'][1],str(self.project.resolve()))
        self.assertIn('NOT EXECUTED',result['message'])
        self.assertNotIn('PASS',result['message'])
        mocked.assert_not_called()
        self.assertFalse((self.root/'logs').exists())
    def test_exact_project_optin_and_boundary(self):
        # The checkout itself may live under the Windows scratch root (git worktrees under the scratch root);
        # point SCRATCH elsewhere so 'no opt-in' really means outside scratch on every machine.
        with patch.object(self.common,'SCRATCH',r'Q:\ccgs-test-no-scratch'):
            for allow in (None,str(self.root),str(self.root/'other.uproject')):
                with self.subTest(allow=allow):self.assertEqual(self.execute(allow_project=allow)['exit_code'],2)
        self.assertFalse(self.common.inside(self.root.with_name(self.root.name+'neighbor'),self.root))
    def test_missing_engine(self):
        self.assertEqual(self.execute(ue_root=str(self.root/'missing'))['exit_code'],3)
    def test_config_priority_and_ambiguity(self):
        config=self.root/'project.yaml';config.write_text('engine:\n  path: /first\n  path: /second\n')
        with patch.dict(os.environ,{},clear=True):
            with self.assertRaises(ValueError):self.common.engine_root(None,config)
            self.assertEqual(self.common.engine_root('/explicit',config),Path('/explicit'))
            with patch.dict(os.environ,{'UE_ROOT':'/env'}):self.assertEqual(self.common.engine_root(None,config),Path('/env'))
    def test_timeout_nonzero_missing_and_stale(self):
        with patch.object(self.common.subprocess,'run',side_effect=subprocess.TimeoutExpired('ue',1)):
            self.assertIn('timeout',self.execute()['message'])
        with patch.object(self.common.subprocess,'run',return_value=subprocess.CompletedProcess([],7)):
            result=self.execute();self.assertEqual(result['exit_code'],3);self.assertEqual(result['engine_exit'],7)
        with patch.object(self.common.subprocess,'run',return_value=subprocess.CompletedProcess([],0)):
            self.assertFalse(self.execute()['fresh_log'])
        def stale(command,**kwargs):
            log=Path(next(a.split('=',1)[1] for a in command if a.startswith('-abslog=')))
            log.write_text('old');os.utime(log,(1,1));return subprocess.CompletedProcess(command,0)
        with patch.object(self.common.subprocess,'run',side_effect=stale):
            self.assertIn('stale',self.execute()['message'])
    def test_fresh_log_and_unique_capture_no_shell(self):
        seen=[]
        def fresh(command,**kwargs):
            self.assertNotIn('shell',kwargs)
            self.assertIn('stdout',kwargs)  # keep engine stdout separate from JSON report
            log=Path(next(a.split('=',1)[1] for a in command if a.startswith('-abslog=')))
            log.write_text('fresh');seen.append(log);return subprocess.CompletedProcess(command,0)
        with patch.object(self.common.subprocess,'run',side_effect=fresh):
            for _ in range(2):
                result=self.execute();self.assertTrue(result['fresh_log']);self.assertEqual(result['state'],'EXECUTED')
        self.assertNotEqual(seen[0],seen[1])
    def test_future_or_preexisting_log_not_current_evidence(self):
        import time
        def future(command,**kwargs):
            log=Path(next(a.split('=',1)[1] for a in command if a.startswith('-abslog=')))
            log.write_text('future');later=time.time()+100;os.utime(log,(later,later))
            return subprocess.CompletedProcess(command,0)
        with patch.object(self.common.subprocess,'run',side_effect=future):
            self.assertFalse(self.execute()['fresh_log'])
        from types import SimpleNamespace
        old=self.root/'logs'/'ue-collision.log';old.write_text('pre-existing')
        with patch.object(self.common.uuid,'uuid4',return_value=SimpleNamespace(hex='collision')):
            with patch.object(self.common.subprocess,'run') as engine:
                self.assertEqual(self.execute()['exit_code'],3)
                engine.assert_not_called()

    def test_refactored_dv_preserves_raw_artifact_locations(self):
        import ue_data_validation as dv
        def fresh(command,**kwargs):
            log=Path(next(a.split('=',1)[1] for a in command if a.startswith('-abslog=')))
            log.write_text('synthetic unknown log')
            return subprocess.CompletedProcess(command,0)
        with patch.object(self.common.subprocess,'run',side_effect=fresh):
            rc,message=dv.run(self.namespace())
        self.assertEqual(rc,3)
        self.assertIn('Log:',message)
        self.assertIn('Console:',message)
        self.assertIn('.console.log',message)

    @unittest.skipUnless(os.name=='posix','Linux generated executable contract')
    def test_real_linux_executable_exit_and_timeout(self):
        exe=self.engine/'Engine/Binaries/Win64/UnrealEditor-Cmd.exe'
        exe.write_text('#!/usr/bin/env python3\nprint("not UE")\nraise SystemExit(8)\n');exe.chmod(0o700)
        self.assertEqual(self.execute()['engine_exit'],8)
        exe.write_text('#!/usr/bin/env python3\nimport time\ntime.sleep(30)\n')
        result=self.execute(timeout=0.05)
        self.assertEqual(result['exit_code'],3);self.assertIn('timeout',result['message'])
    def test_records_opaque_payload_prefix_and_multiline(self):
        text='[2026.11.07-04.58.49:421][  0]LogTemp: Warning: "LogBlueprint: Error: fake"\n  LogBlueprint: Error: continuation\nLogBlueprint: Error: actual\n'
        rows=self.common.ue_records(text)
        self.assertEqual(len(rows),2)
        self.assertEqual([(r['category'],r['severity']) for r in rows],[('LogTemp','Warning'),('LogBlueprint','Error')])
        self.assertEqual(rows[0]['line'],1)


if __name__=='__main__':unittest.main(verbosity=2)
