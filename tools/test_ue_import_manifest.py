#!/usr/bin/env python3
"""Own synthetic files/metadata only: no FBX parsing or UE runtime claim."""
import copy,csv,hashlib,importlib.util,json,os
from pathlib import Path
import subprocess,sys,tempfile,unittest
from unittest.mock import patch
import asset_provenance as provenance

HERE=Path(__file__).parent
SCOPE='/Game/CCGSTest/Import'
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
class ImportTests(unittest.TestCase):
 def setUp(self):
  tmp=HERE.parent/'test-temp';tmp.mkdir(exist_ok=True)
  self.tmp=tempfile.TemporaryDirectory(dir=tmp);self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name).resolve()
  self.project=self.wf('Fixture.uproject','{}');self.source=self.wf('SourceArt/mesh.fbx','SYNTHETIC NOT AN FBX')
  for n in ('terms','creation','review'):self.wf('Evidence/'+n,'SYNTHETIC NOT LEGAL EVIDENCE')
  self.provenance()
  self.meta=dict(kind='static',skeleton=None,weights=None,lods=1,nanite='off',material_slots=['Body'],rig=None,abp=None,animations=[])
  self.item=dict(id='Mesh1',source='SourceArt/mesh.fbx',sha256=self.sha(self.source),dest=SCOPE+'/SM_Test',kind='static',source_metadata=copy.deepcopy(self.meta),expected=copy.deepcopy(self.meta))
  self.m=dict(schema='ccgs.interchange-manifest',version=1,project='Fixture.uproject',scope=SCOPE,pipeline=dict(asset='/Game/CCGSTest/Pipelines/Strict',config={'preserve_declared':True}),items=[self.item])
  self.ledger=dict(schema='ccgs.interchange-ledger',version=1,project=str(self.project),scope=SCOPE,history=[])
  self.obs=dict(schema='ccgs.interchange-observation',version=1,project=str(self.project),scope=SCOPE,captured_at=100,complete=True,assets=[])
 def wf(self,rel,text):
  p=self.root/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text);return p
 def sha(self,p):return hashlib.sha256(p.read_bytes()).hexdigest()
 def provenance(self,**change):
  row=dict.fromkeys(provenance.HEADER,'');row.update(path_prefix='SourceArt/',source='SYNTHETIC independent creation',licence='own',interactive_licence='no',schema_version='2',tag='wlasny_PP',source_files='[]',terms_ref='Evidence/terms',evidence_ref='Evidence/creation',review_ref='Evidence/review',terms_status='reviewed',commercial_use='yes');row.update(change)
  p=self.root/'docs/ASSET_PROVENANCE.csv';p.parent.mkdir(exist_ok=True)
  with p.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=provenance.HEADER);w.writeheader();w.writerow(row)
 def module(self):
  p=HERE/'ue_import_manifest.py';self.assertTrue(p.exists(),'planner not implemented')
  spec=importlib.util.spec_from_file_location('import_tested',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
 def args(self):return dict(root=self.root,project=self.project,allow_project=self.project,target_root=SCOPE,max_age=60,now=100)
 def plan(self,**kw):return self.module().assess(self.m,self.ledger,self.obs,**dict(self.args(),**kw))
 def receipt(self):
  fp=digest(dict(project=str(self.project),scope=SCOPE,pipeline=self.m['pipeline'],item=self.item))
  r=dict(id=self.item['id'],dest=self.item['dest'],fingerprint=fp,metadata_digest=digest(self.meta),receipt_id='receipt1',status='verified',recorded_at=99)
  self.ledger['history']=[r]
  self.obs['assets']=[dict(id=self.item['id'],dest=self.item['dest'],receipt_id='receipt1',metadata=copy.deepcopy(self.meta))]
 def test_first_plan_import_preparation_not_asset_pass(self):
  rc,o=self.plan();self.assertEqual(rc,0,o);self.assertEqual(o['items'][0]['action'],'IMPORT');self.assertEqual(o['execution'],'DRY RUN / NOT EXECUTED');self.assertFalse(o['asset_quality_assessed']);self.assertFalse(o['commercial_release_authorized'])
 def test_second_identical_plan_noop_no_duplicate(self):
  self.receipt();rc,o=self.plan();self.assertEqual(rc,0,o);self.assertEqual([x['action'] for x in o['items']],['NOOP']);self.assertFalse(o['runtime_verified'])
 def test_changes_require_explicit_exact_reimport_optin(self):
  self.receipt();self.m['pipeline']['config']['preserve_declared']=False
  rc,o=self.plan();self.assertEqual(rc,0,o);self.assertEqual(o['items'][0]['action'],'REIMPORT');self.assertFalse(o['items'][0]['optin_present'])
  rc,o=self.plan(allow_reimport=['Mesh1']);self.assertEqual(rc,0);self.assertTrue(o['items'][0]['optin_present'])
  self.assertEqual(self.plan(allow_reimport=['*'])[0],2)
 def test_changed_source_hash_reimport_not_fresh_import(self):
  self.receipt();self.source.write_text('SYNTHETIC CHANGED');self.item['sha256']=self.sha(self.source)
  rc,o=self.plan();self.assertEqual(rc,0,o);self.assertEqual(o['items'][0]['action'],'REIMPORT')
 def test_hash_mismatch_fail(self):
  self.item['sha256']='0'*64;self.assertEqual(self.plan()[0],1)
 def test_missing_ledger_and_invalid_header_never_assume_empty(self):
  self.ledger=None;self.assertEqual(self.plan()[0],3)
  self.ledger={};self.assertEqual(self.plan()[0],3)
 def test_expected_missing_or_foreign_target_conflict(self):
  self.receipt();self.obs['assets']=[];self.assertEqual(self.plan()[0],3)
  self.receipt();self.obs['assets'][0]['id']='Other';self.assertEqual(self.plan()[0],3)
 def test_occupied_untracked_target_is_conflict_no_overwrite(self):
  self.receipt();self.ledger['history']=[];self.assertEqual(self.plan()[0],3)
 def test_stale_receipt_changed_metadata_partial_status(self):
  for mutation in ('receipt','metadata','partial'):
   self.receipt()
   if mutation=='receipt':self.obs['assets'][0]['receipt_id']='other'
   if mutation=='metadata':self.obs['assets'][0]['metadata']['material_slots']=['Other']
   if mutation=='partial':self.ledger['history'][0]['status']='partial'
   with self.subTest(mutation=mutation):self.assertEqual(self.plan()[0],3)
 def test_observation_complete_fresh_exact_context(self):
  for change in ({'complete':False},{'captured_at':0},{'captured_at':101},{'captured_at':True},{'scope':SCOPE+'Other'},{'project':'other'}):
   before=copy.deepcopy(self.obs);self.obs.update(change)
   with self.subTest(change=change):self.assertEqual(self.plan()[0],3)
   self.obs=before
 def test_id_case_path_dest_source_collisions(self):
  for change in ({'id':'mesh1'},{'dest':SCOPE+'/sm_test'},{'id':'Other'}):
   self.m['items']=[self.item,dict(self.item,**change)];self.assertEqual(self.plan()[0],1)
 def test_source_boundary_traversal_windows_symlink_and_case(self):
  for source in ('../mesh.fbx','SourceArtOther/mesh.fbx','C:/mesh.fbx','SourceArt/../mesh.fbx','SourceArt/Mesh.fbx'):
   self.item['source']=source
   with self.subTest(source=source):self.assertEqual(self.plan()[0],1)
  self.item['source']='SourceArt/link.fbx';(self.root/self.item['source']).symlink_to(self.source);self.assertEqual(self.plan()[0],1)
 def test_target_scope_and_exact_project_optin(self):
  self.assertEqual(self.plan(allow_project=self.root)[0],2)
  self.item['dest']=SCOPE+'Other/SM_Test';self.assertEqual(self.plan()[0],1)
  self.assertEqual(self.plan(target_root='/Game')[0],2)
 def test_unsupported_kind_and_missing_metadata_not_assessed(self):
  for kind in ('unknown','animation','texture'):
   self.item['kind']=kind;self.assertEqual(self.plan()[0],3)
  self.item['kind']='static';del self.item['source_metadata']['lods'];self.assertEqual(self.plan()[0],3)
 def skeletal(self):
  self.meta.update(kind='skeletal',skeleton='/Game/CCGSTest/Rig.Rig',weights='present',rig='present',abp='/Game/CCGSTest/ABP.ABP',animations=['/Game/CCGSTest/Anim.Anim'])
  self.item.update(kind='skeletal',source_metadata=copy.deepcopy(self.meta),expected=copy.deepcopy(self.meta))
 def test_skeletal_declared_complete_prepares_without_claiming_geometry_verified(self):
  self.skeletal();rc,out=self.plan();self.assertEqual(rc,0,out);self.assertEqual(out['items'][0]['action'],'IMPORT');self.assertFalse(out['asset_quality_assessed']);self.assertFalse(out['runtime_verified'])
 def test_missing_rig_abp_animation_skeleton_weights_block(self):
  self.skeletal()
  for field,value in [('skeleton',None),('weights',None),('rig',None),('abp',None),('animations',[])]:
   original=copy.deepcopy(self.item['source_metadata']);self.item['source_metadata'][field]=value
   with self.subTest(field=field):self.assertEqual(self.plan()[0],3)
   self.item['source_metadata']=original
 def test_slot_order_kind_and_preservation_mismatch_fail(self):
  self.item['expected']['material_slots']=['Other'];self.assertEqual(self.plan()[0],1)
  self.item['expected']=copy.deepcopy(self.meta);self.item['source_metadata']['kind']='skeletal';self.assertEqual(self.plan()[0],1)
 def test_invalid_lod_counts_and_nanite_by_type(self):
  for value in (0,-1,True,1.0,'1',None):
   self.item['source_metadata']['lods']=value
   with self.subTest(lods=value):self.assertEqual(self.plan()[0],3)
  self.item['source_metadata']=copy.deepcopy(self.meta);self.item['expected']['nanite']=self.item['source_metadata']['nanite']='on';self.assertEqual(self.plan()[0],0)
  self.skeletal();self.item['source_metadata']['nanite']=self.item['expected']['nanite']='on';self.assertEqual(self.plan()[0],3)
 def test_unknown_provenance_no_legal_pass_daz_policy_reused(self):
  self.provenance(tag='licencja_nieznana');self.assertEqual(self.plan()[0],1)
  self.provenance(source='daz://synthetic',licence='custom',licence_ref='Evidence/terms',tag='producent_1_1');self.assertEqual(self.plan()[0],1)
 def test_zero_items_unknown_fields_and_noninteger_versions(self):
  self.m['items']=[];self.assertEqual(self.plan()[0],3)
  self.m['items']=[self.item];self.m['version']=True;self.assertEqual(self.plan()[0],3)
 def test_diff_same_listing_and_byte_change_not_idempotency_pass(self):
  mod=self.module();listing=dict(schema='ccgs.asset-file-listing',version=1,files=[dict(path='Content/A.uasset',size=3,sha256='a'*64)])
  rc,o=mod.diff_listings(listing,listing);self.assertEqual(rc,0);self.assertEqual(o['changed'],[])
  changed=copy.deepcopy(listing);changed['files'][0]['sha256']='b'*64
  self.assertEqual(mod.diff_listings(listing,changed)[0],1)
 def test_cli_dry_plan_json_no_asset_write(self):
  self.module()
  for n,data in [('m',self.m),('l',self.ledger),('o',self.obs)]:self.wf(n+'.json',json.dumps(data))
  cmd=[sys.executable,str(HERE/'ue_import_manifest.py'),'plan','--root',str(self.root),'--project',str(self.project),'--allow-project',str(self.project),'--target-root',SCOPE,'--max-age',str(10**12),'--manifest','m.json','--state','l.json','--observation','o.json']
  p=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(p.returncode,0,p.stdout+p.stderr);self.assertEqual(json.loads(p.stdout)['execution'],'DRY RUN / NOT EXECUTED');self.assertFalse((self.root/'Content').exists())
 def test_duplicate_json_keys_and_nonfinite_are_rejected(self):
  mod=self.module()
  for text in ('{"version":1,"version":1}','{"a":NaN}','{"a":Infinity}'):
   with self.subTest(text=text),self.assertRaises(ValueError):mod.loads(text)
 def test_unassessed_has_concrete_issue_and_no_false_fail_status(self):
  self.ledger=None;rc,out=self.plan()
  self.assertEqual(rc,3);self.assertTrue(out['issues']);self.assertEqual(out['status'],'NOT ASSESSED')
  self.item['sha256']='0'*64;rc,out=self.plan();self.assertEqual(rc,1);self.assertEqual(out['status'],'FAIL');self.assertTrue(out['issues'])
 def test_missing_orphan_ledger_asset_reserves_destination(self):
  self.receipt();self.obs['assets']=[];self.item['id']='NewOwner'
  self.assertEqual(self.plan()[0],3)
 def test_orphan_receipt_retained_when_asset_still_observed(self):
  self.receipt();original=copy.deepcopy(self.ledger)
  other=copy.deepcopy(self.item);other['id']='Other';other['dest']=SCOPE+'/SM_Other';other['source']='SourceArt/other.fbx';self.wf(other['source'],'SYNTHETIC NOT AN FBX');other['sha256']=self.sha(self.root/other['source'])
  self.m['items']=[other];rc,out=self.plan();self.assertEqual(rc,0,out);self.assertEqual(out['orphan_receipt_ids'],['receipt1']);self.assertEqual(self.ledger,original)
 def test_review_i1_observed_id_at_other_target_conflicts_exact_and_alias(self):
  for owner in ('Mesh1','mesh1'):
   self.obs['assets']=[dict(id=owner,dest=SCOPE+'/SM_AlreadyHere',receipt_id='ForeignReceipt',metadata=copy.deepcopy(self.meta))]
   rc,out=self.plan();self.assertEqual(rc,3,out);self.assertTrue(out['issues'])
 def test_review_i1_other_owner_at_other_target_is_not_false_conflict(self):
  self.obs['assets']=[dict(id='Other',dest=SCOPE+'/SM_AlreadyHere',receipt_id='ForeignReceipt',metadata=copy.deepcopy(self.meta))]
  rc,out=self.plan();self.assertEqual(rc,0,out);self.assertEqual(out['items'][0]['action'],'IMPORT')
 def test_review_i1_actual_cli_owner_alias_conflict(self):
  for owner in ('Mesh1','mesh1'):
   self.obs['assets']=[dict(id=owner,dest=SCOPE+'/SM_AlreadyHere',receipt_id='ForeignReceipt',metadata=copy.deepcopy(self.meta))]
   for name,obj in [('m',self.m),('l',self.ledger),('o',self.obs)]:self.wf(name+'.json',json.dumps(obj))
   cmd=[sys.executable,str(HERE/'ue_import_manifest.py'),'plan','--root',str(self.root),'--project',str(self.project),'--allow-project',str(self.project),'--target-root',SCOPE,'--max-age',str(10**12),'--manifest','m.json','--state','l.json','--observation','o.json']
   result=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(result.returncode,3,result.stdout);self.assertTrue(json.loads(result.stdout)['issues'])
 def test_review_i1_ledger_observation_identity_global_binding(self):
  self.receipt();self.item['dest']=SCOPE+'/SM_Moved'
  self.assertEqual(self.plan()[0],3)
  self.receipt();self.obs['assets'][0]['id']='mesh1';self.assertEqual(self.plan()[0],3)
 def test_cli_missing_project_flags_usage_not_unassessed(self):
  import subprocess,sys
  (self.root/'m.json').write_text(json.dumps(self.m))
  for flag in ('--project','--allow-project'):
   cmd=[sys.executable,str(Path(__file__).with_name('ue_import_manifest.py')),'validate','--root',str(self.root),'--target-root',SCOPE,'--manifest','m.json',flag,str(self.project)]
   result=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(result.returncode,2,result.stdout)
 def test_cli_known_hash_failure_is_versioned_fail(self):
  import subprocess,sys
  self.item['sha256']='0'*64;(self.root/'m.json').write_text(json.dumps(self.m))
  cmd=[sys.executable,str(Path(__file__).with_name('ue_import_manifest.py')),'validate','--root',str(self.root),'--project',str(self.project),'--allow-project',str(self.project),'--target-root',SCOPE,'--manifest','m.json']
  result=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(result.returncode,1,result.stdout)
  out=json.loads(result.stdout);self.assertEqual(out['status'],'FAIL');self.assertEqual(out['version'],1)
 def test_cli_blank_root_is_usage_not_cwd_optin(self):
  self.module();self.wf('m.json',json.dumps(self.m))
  cmd=[sys.executable,str(HERE/'ue_import_manifest.py'),'validate','--root','','--project',str(self.project),'--allow-project',str(self.project),'--target-root',SCOPE,'--manifest','m.json']
  p=subprocess.run(cmd,cwd=self.root,capture_output=True,text=True);self.assertEqual(p.returncode,2,p.stdout)
if __name__=='__main__':unittest.main(verbosity=2)
