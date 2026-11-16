#!/usr/bin/env python3
"""Explicit FAKE Unreal/read-only API and callback contracts, not runtime tests."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace
import unittest
from test_ue_import_manifest import ImportTests,SCOPE

class AdapterTests(ImportTests):
 # Reuse fixture helpers only; mask inherited test methods below to avoid
 # re-running/counting planner tests as new adapter coverage.
 def adapter(self):
  p=Path(__file__).with_name('ue_interchange_adapter.py');self.assertTrue(p.exists(),'adapter not implemented')
  spec=importlib.util.spec_from_file_location('adapter_tested',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
 def fake(self):
  calls=[]
  def call(name,result):
   def f(*a,**k):calls.append((name,a,k));return result
   return f
  manager=SimpleNamespace(can_translate_source_data=call('can_translate',True),import_asset=call('IMPORT_MUST_NOT_RUN',[]),reimport_asset=call('REIMPORT_MUST_NOT_RUN',[]))
  ue=SimpleNamespace(Paths=SimpleNamespace(get_project_file_path=call('project',str(self.project))),InterchangeManager=SimpleNamespace(get_interchange_manager_scripted=call('manager',manager),create_source_data=call('source',object())),EditorAssetLibrary=SimpleNamespace(list_assets=call('list_assets',[])),ImportAssetParameters=type('Parameters',(),{}))
  return ue,calls,manager
 def run_adapter(self,ue,dry_run):return self.adapter().preflight(self.m,self.ledger,self.obs,unreal=ue,dry_run=dry_run,**self.args())
 def test_adapter_dry_run_has_zero_ue_calls(self):
  ue,calls,_=self.fake();rc,o=self.run_adapter(ue,True)
  self.assertEqual(rc,0,o);self.assertEqual(calls,[]);self.assertEqual(o['execution'],'DRY RUN / NOT EXECUTED')
 def test_adapter_probe_documented_calls_but_import_stays_blocked(self):
  ue,calls,_=self.fake();rc,o=self.run_adapter(ue,False)
  self.assertEqual(rc,3,o);self.assertTrue(o['blockers']);self.assertFalse(o['runtime_verified'])
  self.assertEqual([c[0] for c in calls],['project','manager','source','can_translate','list_assets'])
  self.assertFalse(any('MUST_NOT_RUN' in c[0] for c in calls))
 def test_adapter_unknown_api_checked_before_probe_and_any_write(self):
  ue,calls,_=self.fake();ue.EditorAssetLibrary.list_assets=None
  rc,o=self.run_adapter(ue,False);self.assertEqual(rc,3);self.assertEqual(calls,[]);self.assertTrue(o['issues'])
 def test_adapter_unknown_manager_api_no_import(self):
  ue,calls,manager=self.fake();manager.reimport_asset=None
  rc,o=self.run_adapter(ue,False);self.assertEqual(rc,3);self.assertFalse(any('MUST_NOT_RUN' in c[0] for c in calls))
 def test_adapter_wrong_active_project_or_translator_never_imports(self):
  ue,calls,manager=self.fake();ue.Paths.get_project_file_path=lambda:str(self.root/'Other.uproject')
  self.assertEqual(self.run_adapter(ue,False)[0],3);self.assertFalse(calls)
  ue,calls,manager=self.fake();manager.can_translate_source_data=lambda *a:False
  self.assertEqual(self.run_adapter(ue,False)[0],3);self.assertFalse(any('MUST_NOT_RUN' in c[0] for c in calls))
 def test_adapter_invalid_late_item_blocks_entire_batch_before_ue(self):
  ue,calls,_=self.fake();self.m['items'].append(dict(self.item,id='Other',dest=SCOPE+'/SM_Other',source='../outside'))
  self.assertNotEqual(self.run_adapter(ue,False)[0],0);self.assertEqual(calls,[])
 def test_adapter_registry_boundary_and_supplied_observation_conflict(self):
  for value in ([SCOPE+'Other/SM_Test.SM_Test'],[SCOPE+'/SM_Foreign.SM_Foreign'],[SCOPE+'/SM_A.NotA'],[SCOPE+'/SM_A.SM_A',SCOPE+'/sm_a.sm_a']):
   ue,calls,_=self.fake();ue.EditorAssetLibrary.list_assets=lambda *a,**k:value
   rc,out=self.run_adapter(ue,False);self.assertEqual(rc,3);self.assertTrue(out['issues']);self.assertNotIn('probed_asset_paths',out);self.assertFalse(any('MUST_NOT_RUN' in c[0] for c in calls))
 def test_adapter_translator_truthy_not_true_is_unknown(self):
  ue,calls,manager=self.fake();manager.can_translate_source_data=lambda *a,**k:1
  rc,out=self.run_adapter(ue,False);self.assertEqual(rc,3);self.assertTrue(out['issues']);self.assertFalse(any('MUST_NOT_RUN' in c[0] for c in calls))
 def test_review_i1_owner_other_target_stops_before_probe(self):
  ue,calls,_=self.fake();self.obs['assets']=[dict(id='mesh1',dest=SCOPE+'/SM_Elsewhere',receipt_id='Foreign',metadata=self.meta)]
  rc,out=self.run_adapter(ue,False);self.assertEqual(rc,3,out);self.assertEqual(calls,[])
 def test_transaction_intent_before_fake_side_effect_and_receipt(self):
  module=self.adapter();events=[];order=[]
  def emit(e):events.append(e);order.append(e['event']);return True
  def operation():order.append('side_effect');return ['SYNTHETIC_OBJECT']
  rc,o=module.capture_attempt('attempt1',[self.item['dest']],operation,lambda result:True,emit)
  self.assertEqual(rc,0,o);self.assertLess(order.index('intent'),order.index('side_effect'));self.assertEqual(events[-1]['event'],'contract_complete');self.assertFalse(o['runtime_verified'])
 def test_transaction_partial_exception_and_failed_receipt_recovery(self):
  module=self.adapter()
  for fail in ('operation','receipt'):
   events=[];touched=[]
   def operation():
    touched.append('SYNTHETIC_SIDE_EFFECT')
    if fail=='operation':raise RuntimeError('SYNTHETIC after side effect')
    return touched
   def emit(e):events.append(e);return True
   rc,o=module.capture_attempt('attempt1',[self.item['dest']],operation,lambda result:False,emit)
   self.assertEqual(rc,3);self.assertTrue(o['partial_side_effects_possible']);self.assertTrue(touched);self.assertEqual(events[-1]['event'],'partial');self.assertTrue(o['recovery']);self.assertFalse(o['auto_deleted'])
 def test_transaction_no_action_when_journal_not_acknowledged(self):
  module=self.adapter();calls=[]
  rc,o=module.capture_attempt('attempt1',[self.item['dest']],lambda:calls.append(1),lambda r:True,lambda e:False)
  self.assertEqual(rc,3);self.assertEqual(calls,[]);self.assertFalse(o['partial_side_effects_possible'])
 def test_transaction_recovery_retained_if_partial_journal_also_fails(self):
  module=self.adapter();events=[]
  def emit(e):
   events.append(e)
   if e['event']=='partial':raise OSError('SYNTHETIC journal failure')
   return True
  def operation():raise RuntimeError('SYNTHETIC after possible effects')
  rc,o=module.capture_attempt('attempt1',[self.item['dest']],operation,lambda r:True,emit)
  self.assertEqual(rc,3);self.assertTrue(o['recovery']);self.assertTrue(o['issues'])

for name in dir(ImportTests):
 if name.startswith('test_') and name not in AdapterTests.__dict__:setattr(AdapterTests,name,None)
# Prevent unittest discovering the imported base a second time.
del ImportTests
if __name__=='__main__':unittest.main(verbosity=2)
