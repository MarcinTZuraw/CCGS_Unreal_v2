#!/usr/bin/env python3
"""BP diagnostics contracts. Log payload grammar is explicitly SYNTHETIC/uncalibrated."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch
import test_ue_data_validation as dv_fixture

HERE=Path(__file__).parent
MODULE=HERE/'ue_bp_compile_report.py'
PREFIX='[2026.11.07-04.58.49:421][  0]'
START='LogInit: Executing Class /Script/UnrealEd.CompileAllBlueprintsCommandlet\n'
END='LogInit: Display: Success - 0 error(s), 0 warning(s)\nExecution of commandlet took: 1.12 seconds\n'


class Preflight(unittest.TestCase):
    def test_bp_report_module_exists(self):self.assertTrue(MODULE.exists(),'BP report missing')


class ParseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec=importlib.util.spec_from_file_location('bp_test',MODULE)
        cls.bp=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.bp)
    def parse(self,text):
        rc,out=self.bp.parse_text(text)
        self.assertEqual(rc,3)  # no real 5.7.4 completion/coverage calibration
        self.assertEqual(out['schema'],'ccgs.bp-compile-diagnostic')
        self.assertEqual(out['version'],1)
        self.assertFalse(out['coverage']['complete'])
        self.assertIsNone(out['coverage']['compiled_assets'])
        return out
    def test_bp_abp_function_node_errors_and_multiple_assets(self):
        text=START+('LogBlueprint: Error: /Game/CCGSTest/BP_Test.BP_Test missing function OldMove\n'
                    'LogBlueprint: Error: /Game/CCGSTest/ABP_Test.ABP_Test invalid animation node / missing skeleton\n')+END
        out=self.parse(text)
        self.assertEqual(out['counts']['errors'],2)
        self.assertEqual([i['asset'] for i in out['issues']],['/Game/CCGSTest/BP_Test.BP_Test','/Game/CCGSTest/ABP_Test.ABP_Test'])
        self.assertEqual([i['asset_kind_hint'] for i in out['issues']],['BP','ABP'])
        self.assertIn('OldMove',out['issues'][0]['message'])
    def test_warning_display_quotes_are_not_nested_errors(self):
        text=START+'LogBlueprint: Warning: Example "LogBlueprint: Error: fake"\nLogTemp: Display: "LogBlueprint: Error: fake"\n'+END
        out=self.parse(text)
        self.assertEqual(out['counts']['errors'],0)
        self.assertEqual(out['counts']['warnings'],1)
    def test_real_prefixed_error_and_fatal_other_category(self):
        out=self.parse(START+PREFIX+'LogBlueprint: Error: /Game/CCGSTest/BP_X.BP_X failure\nLogTemp: Fatal: crash\n'+END)
        self.assertEqual(out['counts']['errors'],2)
        self.assertEqual(out['issues'][1]['category'],'LogTemp')
        self.assertIsNone(out['issues'][1]['asset'])
    def test_indented_multiline_and_new_record_boundaries(self):
        text=START+'LogBlueprint: Error: /Game/CCGSTest/BP_X.BP_X failure\n  function OldMove\n  LogBlueprint: Error: quoted continuation\nLogTemp: Display: new record\n  unrelated details\n'+END
        out=self.parse(text)
        self.assertEqual(len(out['issues']),1)
        self.assertIn('OldMove',out['issues'][0]['message'])
        self.assertNotIn('unrelated',out['issues'][0]['message'])
    def test_quoted_markers_never_authenticate_start_or_completion(self):
        text='LogTemp: Warning: "'+START.strip()+'"\nLogBlueprint: Error: failure\nLogTemp: Display: "Execution of commandlet took: 1.12 seconds"\n'
        out=self.parse(text)
        self.assertFalse(out['markers']['ordered_single_run'])
    def test_truncated_and_multiple_runs_keep_findings_not_false_complete_fail(self):
        for text in (START+'LogBlueprint: Error: failure\n',END+START+'LogBlueprint: Error: failure\n',
                     START+'LogBlueprint: Error: failure\n'+END+START,START+END+START+END):
            with self.subTest(text=text):
                self.assertFalse(self.parse(text)['markers']['ordered_single_run'])
    def test_zero_assets_and_unknown_summary_do_not_pass(self):
        for text in ('',START+END,START+'LogTemp: Display: Compiled 0 blueprints, all good\n'+END,
                     START+'LogTemp: Display: 99 checked all passed\n'+END):
            self.parse(text)
    def test_asset_association_is_lexical_ambiguous_not_first_wins(self):
        out=self.parse(START+'LogBlueprint: Error: /Game/CCGSTest/BP_X.BP_X refers /Game/CCGSTest/BP_Y.BP_Y\n'+END)
        issue=out['issues'][0]
        self.assertIsNone(issue['asset']);self.assertEqual(len(issue['asset_candidates']),2)
        self.assertEqual(issue['asset_association'],'ambiguous')
    def test_json_cli_and_missing_log(self):
        root=HERE.parent/'test-temp';root.mkdir(exist_ok=True)
        import tempfile
        with tempfile.TemporaryDirectory(dir=root) as tmp:
            log=Path(tmp)/'bp synthetic.log';log.write_text(START+'LogBlueprint: Error: failure\n'+END)
            proc=subprocess.run([sys.executable,str(MODULE),'parse','--log',str(log),'--json'],text=True,capture_output=True)
            self.assertEqual(proc.returncode,3)
            self.assertEqual(json.loads(proc.stdout)['counts']['errors'],1)
        self.assertEqual(self.bp.parse_log('/not-a-real-bp-log')[0],3)

    def test_missing_log_is_unavailable_not_clean_diagnostics(self):
        rc,out=self.bp.parse_log(HERE/'missing.log')
        self.assertEqual(rc,3)
        self.assertEqual(out['diagnostics_status'],'UNAVAILABLE')


class RunnerTests(unittest.TestCase):
    setUp=dv_fixture.GateTests.setUp
    @classmethod
    def setUpClass(cls):
        spec=importlib.util.spec_from_file_location('bp_run_test',MODULE)
        cls.bp=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.bp)
    def test_cli_dryrun_json_has_command_and_not_executed(self):
        args=[sys.executable,str(MODULE)]+self.args+['--dry-run','--json']
        proc=subprocess.run(args,text=True,capture_output=True)
        self.assertEqual(proc.returncode,0,proc.stderr)
        out=json.loads(proc.stdout)
        self.assertEqual(out['execution']['state'],'DRY_RUN')
        self.assertIn('-run=CompileAllBlueprints',out['execution']['command'])
        self.assertEqual(out['verdict'],'NOT ASSESSED')
    def test_nonzero_engine_still_preserves_fresh_diagnostics(self):
        def engine(command,**kwargs):
            log=Path(next(a.split('=',1)[1] for a in command if a.startswith('-abslog=')))
            log.write_text(START+'LogBlueprint: Error: /Game/CCGSTest/BP_X.BP_X failure\n'+END)
            return subprocess.CompletedProcess(command,9)
        import argparse
        args=argparse.Namespace(uproject=str(self.project),allow_project=str(self.project),ue_root=str(self.engine),
                               log_dir=str(self.root/'logs'),timeout=1,dry_run=False)
        with patch.object(self.bp.common.subprocess,'run',side_effect=engine):
            rc,out=self.bp.run(args)
        self.assertEqual(rc,3);self.assertEqual(out['counts']['errors'],1)
        self.assertEqual(out['execution']['engine_exit'],9)

    @unittest.skipUnless(sys.platform.startswith('linux'),'generated Linux executable, NOT UE')
    def test_real_generated_process_json_and_raw_capture(self):
        exe=self.engine/'Engine/Binaries/Win64/UnrealEditor-Cmd.exe'
        synthetic=START+'LogBlueprint: Error: /Game/CCGSTest/BP_X.BP_X synthetic node failure\n'+END
        exe.write_text('#!/usr/bin/env python3\nimport sys\nfrom pathlib import Path\n'
                       'print("SYNTHETIC executable noise, not UE")\n'
                       'p=next(a.split("=",1)[1] for a in sys.argv if a.startswith("-abslog="))\n'
                       'Path(p).write_text('+repr(synthetic)+')\n')
        exe.chmod(0o700)
        proc=subprocess.run([sys.executable,str(MODULE)]+self.args+['--json'],text=True,capture_output=True)
        self.assertEqual(proc.returncode,3,proc.stderr)
        out=json.loads(proc.stdout)
        self.assertEqual(out['execution']['engine_exit'],0)
        self.assertEqual(out['counts']['errors'],1)
        self.assertFalse(out['coverage']['complete'])
        self.assertIn('SYNTHETIC',Path(out['execution']['console_log']).read_text())


if __name__=='__main__':unittest.main(verbosity=2)
