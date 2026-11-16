#!/usr/bin/env python3
"""Synthetic CSV/profile contracts only; not Unreal output or hardware evidence."""
from decimal import Decimal
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOL=Path(__file__).with_name('perf_csv_check.py')
GOOD='SampleFPS,TotalFrameMs,DrawCount,TotalMemoryMB\n5,200,999,999\n50,20,10,100\n100,10,5,50\n50,20,0,0\n'


def profile():
    return {'schema':'ccgs.perf-csv-profile','version':1,'profile_id':'synthetic-contract-only',
            'approved':True,'delimiter':',','timing_consistency_tolerance_ms':0,
            'scope':{'scenario':'synthetic fixed route','build':'synthetic-contract',
                     'measurement_schema':'explicit synthetic one-row-per-frame v1',
                     'warmup_rows':1,'sample_count':3},
            'metrics':{
                'target_framerate':{'column':'SampleFPS','unit':'fps','measurement':'presented-frame-rate','budget':50,'aggregate':{'method':'min'}},
                'frame_budget_ms':{'column':'TotalFrameMs','unit':'ms','measurement':'total-frame-duration','budget':20,'aggregate':{'method':'max'}},
                'draw_call_limit':{'column':'DrawCount','unit':'count/frame','measurement':'draw-calls-per-frame','budget':10,'aggregate':{'method':'max'}},
                'memory_ceiling_mb':{'column':'TotalMemoryMB','unit':'MB','measurement':'total-memory','budget':100,'aggregate':{'method':'max'}}}}


class PerfTests(unittest.TestCase):
    def check(self,text=GOOD,p=None):
        self.assertTrue(TOOL.is_file(),'explicit CSV budget checker is not implemented')
        spec=importlib.util.spec_from_file_location('perf_under_test',TOOL)
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        return module.check_text(text,profile() if p is None else p)
    def assert_na(self,text=GOOD,p=None):
        rc,out=self.check(text,p)
        self.assertEqual(rc,3,out);self.assertEqual(out['verdict'],'NOT ASSESSED')
        return out
    def test_good_all_metrics_with_exact_scope_and_warmup(self):
        rc,out=self.check()
        self.assertEqual(rc,0,out);self.assertEqual(out['verdict'],'PASS')
        self.assertEqual(out['schema'],'ccgs.perf-csv-assessment');self.assertEqual(out['version'],1)
        self.assertEqual(out['coverage']['metrics_checked'],4)
        self.assertEqual(out['coverage']['sample_count'],3)
        self.assertEqual(out['coverage']['warmup_rows'],1)
        self.assertEqual(out['scope']['data_row_start'],2)
        self.assertEqual(out['scope']['data_row_end'],4)
        self.assertFalse(out['runtime_verified'])
        self.assertEqual(out['assessment_scope'],'supplied-csv-samples-only')
        for row in out['metrics'].values():self.assertEqual(row['verdict'],'PASS')
    def test_each_metric_breach_is_fail_not_whole_game_claim(self):
        for metric,needle,replacement in [('target_framerate','50,20,10,100','49,20,10,100'),
                ('frame_budget_ms','50,20,10,100','50,21,10,100'),
                ('draw_call_limit','50,20,10,100','50,20,11,100'),
                ('memory_ceiling_mb','50,20,10,100','50,20,10,101')]:
            with self.subTest(metric=metric):
                rc,out=self.check(GOOD.replace(needle,replacement))
                self.assertEqual(rc,1,out);self.assertEqual(out['metrics'][metric]['verdict'],'FAIL')
    def test_no_budget_or_mapping_is_partial_not_global_pass(self):
        for key in profile()['metrics']:
            for missing in ('budget','column','unit','measurement','aggregate'):
                p=profile();del p['metrics'][key][missing]
                with self.subTest(metric=key,missing=missing):
                    out=self.assert_na(p=p)
                    self.assertEqual(out['metrics'][key]['verdict'],'NOT ASSESSED')
                    self.assertLess(out['coverage']['metrics_checked'],4)
    def test_missing_metric_and_null_budget_are_not_pass(self):
        p=profile();del p['metrics']['draw_call_limit'];self.assert_na(p=p)
        p=profile();p['metrics']['draw_call_limit']['budget']=None;self.assert_na(p=p)
    def test_missing_required_column_preserves_other_finding_but_na_overall(self):
        text=GOOD.replace('SampleFPS','NotMapped').replace('50,20,10,100','50,21,10,100')
        out=self.assert_na(text)
        self.assertEqual(out['metrics']['frame_budget_ms']['verdict'],'FAIL')
        self.assertEqual(out['coverage']['metrics_checked'],3)
    def test_unapproved_example_profile_is_not_assessed(self):
        p=profile();p['approved']=False;p['metrics']['target_framerate']['budget']=None
        self.assert_na(p=p)
    def test_profile_schema_version_approval_and_unknown_fields(self):
        for key,value in [('schema','unknown'),('version',True),('version',2),('approved','true'),('profile_id',42),('surprise',1)]:
            p=profile();p[key]=value
            with self.subTest(key=key,value=value):self.assertEqual(self.check(p=p)[0],2)
    def test_profile_wrong_container_types(self):
        for p in ([],True,'profile',{}, {'schema':'ccgs.perf-csv-profile','version':1}):
            self.assertEqual(self.check(p=p)[0],2)
        for key in ('scope','metrics'):
            p=profile();p[key]=[];self.assertEqual(self.check(p=p)[0],2)
    def test_unknown_metric_case_and_duplicate_column_mapping(self):
        p=profile();p['metrics']['Target_Framerate']=p['metrics'].pop('target_framerate')
        self.assertEqual(self.check(p=p)[0],2)
        p=profile();p['metrics']['draw_call_limit']['column']='TotalFrameMs';self.assertEqual(self.check(p=p)[0],2)
    def test_units_and_semantics_no_game_thread_or_gpu_inference(self):
        for key,field,value in [('frame_budget_ms','measurement','game-thread-duration'),
                ('target_framerate','measurement','gpu-duration'),('frame_budget_ms','unit','seconds'),
                ('memory_ceiling_mb','unit','MiB'),('draw_call_limit','unit','ms')]:
            p=profile();p['metrics'][key][field]=value
            with self.subTest(key=key,field=field):self.assertEqual(self.check(p=p)[0],2)
        self.assert_na(GOOD.replace('TotalFrameMs','ThreadGame'))
    def test_invalid_budget_types_values_and_integer_count_limit(self):
        for key in profile()['metrics']:
            for value in (True,-1,'50',float('nan'),float('inf')):
                p=profile();p['metrics'][key]['budget']=value
                with self.subTest(metric=key,value=value):self.assertEqual(self.check(p=p)[0],2)
        p=profile();p['metrics']['draw_call_limit']['budget']=5.5;self.assertEqual(self.check(p=p)[0],2)
        for key in ('target_framerate','frame_budget_ms','memory_ceiling_mb'):
            p=profile();p['metrics'][key]['budget']=0;self.assertEqual(self.check(p=p)[0],2)
    def test_target_frame_budget_consistency_and_explicit_tolerance(self):
        p=profile();p['metrics']['frame_budget_ms']['budget']=21;self.assertEqual(self.check(p=p)[0],2)
        p['timing_consistency_tolerance_ms']=1;self.assertEqual(self.check(p=p)[0],0)
        for value in (-1,None,True,float('nan')):
            p=profile();p['timing_consistency_tolerance_ms']=value;self.assertEqual(self.check(p=p)[0],2)
        p=profile();del p['timing_consistency_tolerance_ms'];self.assertEqual(self.check(p=p)[0],2)
    def test_explicit_aggregates_nearest_rank_and_no_hidden_stats(self):
        p=profile();p['metrics']['frame_budget_ms']['aggregate']={'method':'mean'}
        rc,out=self.check(p=p);self.assertEqual(rc,0);self.assertAlmostEqual(out['metrics']['frame_budget_ms']['value'],50/3)
        self.assertNotIn('p95',out['metrics']['frame_budget_ms'])
        p['metrics']['frame_budget_ms']['aggregate']={'method':'percentile','p':95}
        self.assertEqual(self.check(p=p)[1]['metrics']['frame_budget_ms']['value'],20)
        p['metrics']['target_framerate']['aggregate']={'method':'percentile','p':5}
        self.assertEqual(self.check(p=p)[1]['metrics']['target_framerate']['value'],50)
    def test_invalid_aggregate_and_percentile(self):
        for agg in ({},{'method':'p95'},{'method':'percentile'},{'method':'max','p':95},
                {'method':'percentile','p':0},{'method':'percentile','p':101},
                {'method':'percentile','p':True},{'method':'percentile','p':float('inf')}):
            p=profile();p['metrics']['frame_budget_ms']['aggregate']=agg
            with self.subTest(aggregate=agg):self.assertEqual(self.check(p=p)[0],2)
    def test_warmup_changes_only_explicitly_selected_rows(self):
        p=profile();p['scope']['warmup_rows']=0;p['scope']['sample_count']=4
        rc,out=self.check(p=p);self.assertEqual(rc,1);self.assertEqual(out['scope']['data_row_start'],1)
    def test_scope_counts_no_truncation_or_implicit_extra_rows(self):
        for key in ('warmup_rows','sample_count'):
            for value in (-1,True,1.5,'3'):
                p=profile();p['scope'][key]=value
                with self.subTest(key=key,value=value):self.assertEqual(self.check(p=p)[0],2)
        p=profile();p['scope']['sample_count']=0;self.assertEqual(self.check(p=p)[0],2)
        p=profile();p['scope']['sample_count']=2;self.assert_na(p=p)
        p=profile();p['scope']['sample_count']=4;self.assert_na(p=p)
    def test_scope_provenance_required_and_pie_not_budget_evidence(self):
        for key in ('scenario','build','measurement_schema'):
            p=profile();p['scope'][key]='';self.assertEqual(self.check(p=p)[0],2)
        p=profile();p['scope']['build']='PIE';self.assertEqual(self.check(p=p)[0],2)
    def test_empty_header_only_and_nontext(self):
        for text in ('','\n','SampleFPS,TotalFrameMs,DrawCount,TotalMemoryMB\n',None):self.assert_na(text)
    def test_csv_bom_crlf_quoted_fields_and_explicit_delimiter(self):
        self.assertEqual(self.check('\ufeff'+GOOD.replace('\n','\r\n'))[0],0)
        self.assertEqual(self.check(GOOD.replace('SampleFPS','"SampleFPS"'))[0],0)
        p=profile();p['delimiter']=';';self.assertEqual(self.check(GOOD.replace(',',';'),p)[0],0)
        p['delimiter']='auto';self.assertEqual(self.check(p=p)[0],2)
    def test_duplicate_empty_and_case_duplicate_headers(self):
        for header in ('SampleFPS,SampleFPS,DrawCount,TotalMemoryMB',
                       'SampleFPS,samplefps,DrawCount,TotalMemoryMB',
                       'SampleFPS,,DrawCount,TotalMemoryMB'):
            self.assert_na(header+'\n'+GOOD.split('\n',1)[1])
    def test_multiple_sections_repeated_headers_ragged_and_blank_rows(self):
        for text in (GOOD+'[Metadata],x\n',GOOD+GOOD,GOOD+'\n',
                     GOOD.replace('50,20,10,100','50,20,10'),GOOD.replace('50,20,10,100','50,20,10,100,99')):
            self.assert_na(text)
    def test_invalid_csv_quotes(self):
        self.assert_na(GOOD.replace('50,20,10,100','"50,20,10,100'))
    def test_nonfinite_formula_negative_nonnumeric_and_missing_cells(self):
        for bad in ('NaN','Inf','Infinity','-Infinity','1e9999','=1+1','false','','-1','1_000','1e-9999'):
            with self.subTest(value=bad):self.assert_na(GOOD.replace('50,20,10,100',bad+',20,10,100'))
        self.assert_na(GOOD.replace('50,20,10,100','50,20,1.5,100'))
    def test_invalid_warmup_is_not_silently_hidden(self):
        self.assert_na(GOOD.replace('5,200,999,999','NaN,200,999,999'))
    def test_exact_mean_does_not_round_a_small_breach_into_pass(self):
        p=profile();p['metrics']['frame_budget_ms']['aggregate']={'method':'mean'}
        text=GOOD.replace('100,10,5,50','100,20,5,50').replace('50,20,10,100','50,20.000000000000000000000000000001,10,100')
        rc,out=self.check(text,p)
        self.assertEqual(rc,1,out)
        self.assertEqual(out['metrics']['frame_budget_ms']['verdict'],'FAIL')
    def test_percentile_rank_preserves_explicit_decimal_probability(self):
        p=profile();p['metrics']['frame_budget_ms']['aggregate']={'method':'percentile','p':Decimal('33.33333333333333333333333333')}
        rc,out=self.check(p=p)
        self.assertEqual(rc,0)
        self.assertEqual(out['metrics']['frame_budget_ms']['value'],10)
    def test_timing_consistency_is_not_a_rounded_implicit_tolerance(self):
        p=profile();p['metrics']['target_framerate']['budget']=3
        p['metrics']['frame_budget_ms']['budget']=Decimal('333.3333333333333333333333333')
        self.assertEqual(self.check(p=p)[0],2)
    def test_extreme_numeric_configuration_is_handled_not_traceback(self):
        p=profile();p['metrics']['target_framerate']['budget']=10**5000
        try:rc,out=self.check(p=p)
        except ValueError as exc:self.fail('unhandled numeric configuration: '+str(exc))
        self.assertEqual(rc,2,out)

    def test_excessive_numeric_precision_is_unsupported_not_rounded(self):
        self.assert_na(GOOD.replace('50,20,10,100','1.'+'0'*1001+'1,20,10,100'))

    def test_report_exposes_explicit_timing_tolerance(self):
        p=profile();p['timing_consistency_tolerance_ms']=1
        rc,out=self.check(p=p)
        self.assertEqual(rc,0)
        self.assertIn('timing_consistency_tolerance_ms',out)
        self.assertEqual(out['timing_consistency_tolerance_ms'],1)
        self.assertIn('value_exact',out['metrics']['frame_budget_ms'])

    def test_files_missing_bad_encoding_and_strict_json(self):
        self.assertTrue(TOOL.is_file(),'checker missing')
        spec=importlib.util.spec_from_file_location('perf_files',TOOL);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
        temp=TOOL.parent.parent/'test-temp';temp.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=temp) as tmp:
            csv=Path(tmp)/'data.csv';cfg=Path(tmp)/'profile.json';csv.write_text(GOOD);cfg.write_text(json.dumps(profile()))
            self.assertEqual(mod.check_files(csv,cfg)[0],0)
            self.assertEqual(mod.check_files(csv,None)[0],3)
            self.assertEqual(mod.check_files(csv.with_name('absent'),cfg)[0],3)
            for raw in ('{','{"schema":1,"schema":2}','NaN','[]'):
                cfg.write_text(raw);self.assertEqual(mod.check_files(csv,cfg)[0],2)
            cfg.write_text(json.dumps(profile()))
            csv.write_bytes(b'\xef\xbb\xbf'+GOOD.encode());self.assertEqual(mod.check_files(csv,cfg)[0],0)
            csv.write_bytes(b'\xef\xbb\xbf'*2+GOOD.encode());self.assertEqual(mod.check_files(csv,cfg)[0],3)
            csv.write_bytes(b'\xff\xfeinvalid');self.assertEqual(mod.check_files(csv,cfg)[0],3)
    def test_cli_json_exits_and_absent_profile(self):
        self.assertTrue(TOOL.is_file(),'checker missing')
        temp=TOOL.parent.parent/'test-temp';temp.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=temp) as tmp:
            csv=Path(tmp)/'data with space.csv';cfg=Path(tmp)/'profile.json';csv.write_text(GOOD);cfg.write_text(json.dumps(profile()))
            for text,want in ((GOOD,0),(GOOD.replace('50,20,10,100','49,20,10,100'),1),('',3)):
                csv.write_text(text)
                proc=subprocess.run([sys.executable,str(TOOL),'--csv',str(csv),'--profile',str(cfg)],capture_output=True,text=True)
                self.assertEqual(proc.returncode,want,proc.stderr);json.loads(proc.stdout)
            proc=subprocess.run([sys.executable,str(TOOL),'--csv',str(csv)],capture_output=True,text=True)
            self.assertEqual(proc.returncode,3);self.assertEqual(json.loads(proc.stdout)['verdict'],'NOT ASSESSED')


if __name__=='__main__':unittest.main(verbosity=2)
