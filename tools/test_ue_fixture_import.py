"""FAKE Unreal only; real fixture bytes/journal. NOT UE integration."""
import copy,csv,hashlib,importlib.util,json,sys,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import test_ue_import_manifest as base
from test_gltf_static_fixture import triangle

class Obj:
 def __init__(self,path='',**props):self.path=path;self.props=props
 def get_editor_property(self,key):return self.props[key]
 def get_path_name(self):return self.path+'.'+self.path.rsplit('/',1)[-1]
 def get_name(self):return self.path.rsplit('/',1)[-1]
class StaticMesh(Obj):pass
class Material(Obj):pass
class Package(Obj):
 def get_path_name(self):return self.path
class Pipeline(Obj):pass
class FixtureTests(unittest.TestCase):
 def setUp(self):
  self.helper=base.ImportTests();self.helper.setUp();self.addCleanup(self.helper.doCleanups);self.root=self.helper.root;self.project=self.helper.project
  self.helper.source.unlink();self.source=self.helper.wf('SourceArt/triangle.gltf',json.dumps(triangle()))
  self.pipeline='/Game/CCGSTest/Pipelines/StaticFixture';self.pfile=self.helper.wf('Content/CCGSTest/Pipelines/StaticFixture.uasset','SYNTHETIC PIPELINE NOT A REAL UASSET')
  self.helper.provenance()
  provenance_file=self.root/'docs/ASSET_PROVENANCE.csv'
  with provenance_file.open(newline='') as f:
   reader=csv.DictReader(f);header=reader.fieldnames;row=next(reader)
  with provenance_file.open('w',newline='') as f:
   writer=csv.DictWriter(f,fieldnames=header);writer.writeheader();writer.writerow(row);writer.writerow(dict(row,path_prefix='Content/'))
  self.scope='/Game/CCGSTest/Fixture';self.mesh=self.scope+'/StaticMeshes/SM_Fixture';self.material=self.scope+'/Materials/FixtureMaterial'
  self.m=dict(schema='ccgs.static-fixture-import',version=1,profile='embedded-static-gltf-v1',fixture_id='Fixture',project='Fixture.uproject',scope=self.scope,source='SourceArt/triangle.gltf',sha256=self.sha(self.source),mesh=self.mesh,material=self.material,slot='FixtureMaterial',pipeline=dict(asset=self.pipeline,version='1',sha256=self.sha(self.pfile)))
  marker=dict(schema='ccgs.fixture-optin',version=1,isolated=True,acknowledge_partial=True,fixture_id='Fixture',project='Fixture.uproject',scope=self.scope,source=self.m['source'],mesh=self.mesh,material=self.material,pipeline=self.m['pipeline'])
  self.helper.wf('.ccgs-fixture.json',json.dumps(marker));self.store=self.root/'.ccgs-import';self.store.mkdir();self.context=dict(project=str(self.project),fixture_id='Fixture',scope=self.scope)
  self.ledger=self.store/'ledger.json';self.ledger.write_text(json.dumps(dict(schema='ccgs.fixture-ledger',version=1,context=self.context,pending=None,history=[])))
  self.calls=[];self.objects={};self.failure=None;self.loaded_extra=[]
  self.ue_dirty=[];self.registry_loading=False
  materialpipe=Obj(import_materials=True,create_material_instance_for_parent=False,identify_duplicate_materials=False,asset_name='FixtureMaterial',material_import='MATERIALS',search_location='LOCAL',texture_pipeline=Obj(import_textures=False))
  meshpipe=Obj(import_static_meshes=True,import_skeletal_meshes=False,import_geometry_caches=False,import_morph_targets=False,combine_static_meshes=True,build_nanite=False,collision=False,create_physics_asset=False,update_skeleton_reference_pose=False)
  anim=Obj(import_animations=False,delete_existing_custom_attribute_curves=False,delete_existing_morph_target_curves=False,delete_existing_non_curve_custom_attributes=False)
  self.pipe=Pipeline(self.pipeline,asset_name='SM_Fixture',asset_type_sub_folders=True,scene_name_sub_folder=False,use_source_name_for_asset=False,mesh_pipeline=meshpipe,material_pipeline=materialpipe,animation_pipeline=anim)
  self.pipe.props['common_meshes_properties']=Obj(auto_detect_mesh_type=False,import_lods=False,import_sockets=False,force_all_mesh_as_type='NONE')
  self.objects[self.pipeline]=self.pipe
  def listing(scope,**kw):self.calls.append(('list',scope));return [o.get_path_name() for p,o in self.objects.items() if p.startswith(scope.rstrip('/')+'/')]
  def load(path):self.calls.append(('load',path));return self.objects.get(path.split('.')[0])
  def importing(*args):
   self.calls.append(('import',args));return self.produce()
  def reimporting(*args):
   self.calls.append(('reimport',args));return self.produce()
  def save(obj,only_if_is_dirty=True):
   self.calls.append(('save',obj.path));p=self.file_for(obj.path);p.parent.mkdir(parents=True,exist_ok=True);p.write_text('SYNTHETIC '+obj.path+':'+self.m['sha256']);return self.failure!='save'
  self.manager=SimpleNamespace(can_translate_source_data=lambda *a,**k:True,import_asset=importing,reimport_asset=reimporting,can_reimport=lambda o:[str(self.source)],is_interchange_active=lambda:False)
  self.ue=SimpleNamespace(Paths=SimpleNamespace(get_project_file_path=lambda:str(self.project)),SourceControl=SimpleNamespace(is_enabled=lambda:False),EditorLevelLibrary=SimpleNamespace(get_pie_worlds=lambda include_dedicated_server:[]),EditorAssetLibrary=SimpleNamespace(list_assets=listing,load_asset=load,save_loaded_asset=save),InterchangeManager=SimpleNamespace(get_interchange_manager_scripted=lambda:self.manager,create_source_data=lambda p:p),ImportAssetParameters=lambda:SimpleNamespace(),SoftObjectPath=lambda p:('SOFT',p),InterchangeGenericAssetsPipeline=Pipeline,StaticMesh=StaticMesh,Material=Material,StaticMaterial=Obj,MeshNaniteSettings=Obj,StaticMeshEditorSubsystem=object,InterchangeMaterialImportOption=SimpleNamespace(IMPORT_AS_MATERIALS='MATERIALS'),InterchangeMaterialSearchLocation=SimpleNamespace(LOCAL='LOCAL'),InterchangeForceMeshType=SimpleNamespace(IFMT_NONE='NONE'))
  self.subsystem=SimpleNamespace(get_lod_count=lambda o:o.props['lods'],get_nanite_settings=lambda o:Obj(enabled=o.props['nanite']),get_number_verts=lambda o,lod:o.props['vertices'])
  for cls in ('InterchangeGenericMeshPipeline','InterchangeGenericAnimationPipeline','InterchangeGenericMaterialPipeline','InterchangeGenericTexturePipeline','InterchangeGenericCommonMeshesProperties'):setattr(self.ue,cls,Obj)
  self.ue.get_editor_subsystem=lambda cls:self.subsystem
  self.ue.Object=Obj;self.ue.Package=Package
  def object_iterator(cls):
   self.calls.append(('loaded_inventory',cls));return iter(list(self.objects.values())+self.loaded_extra)
  self.ue.ObjectIterator=object_iterator
  self.ue.EditorLoadingAndSavingUtils=SimpleNamespace(get_dirty_content_packages=lambda:self.ue_dirty)
  self.ue.AssetRegistryHelpers=SimpleNamespace(get_asset_registry=lambda:SimpleNamespace(is_loading_assets=lambda:self.registry_loading))
 def sha(self,p):return hashlib.sha256(p.read_bytes()).hexdigest()
 def file_for(self,path):return self.root/'Content'/(path.removeprefix('/Game/')+'.uasset')
 def produce(self):
  mat=Material(self.material);mesh=StaticMesh(self.mesh,static_materials=[Obj(material_interface=mat,material_slot_name=self.m['slot'])],lods=1,nanite=False,vertices=3)
  self.objects.update({self.material:mat,self.mesh:mesh})
  if self.failure=='raise':raise RuntimeError('SYNTHETIC exception after possible asset creation')
  if self.failure=='extra':self.objects[self.scope+'/Unlisted']=Material(self.scope+'/Unlisted')
  if self.failure=='slot':mesh.props['static_materials'][0].props['material_slot_name']='Other'
  if self.failure=='null':mesh.props['static_materials'][0].props['material_interface']=None
  if self.failure=='lod':mesh.props['lods']=2
  if self.failure=='nanite':mesh.props['nanite']=True
  return None if self.failure=='none' else [mesh,mat]
 def module(self):
  p=Path(__file__).with_name('ue_fixture_import.py');self.assertTrue(p.exists(),'mutating adapter absent');spec=importlib.util.spec_from_file_location('fixture_tested',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
 def run_import(self,**changes):
  args=dict(root=self.root,allow_project=self.project,allow_source=self.source,allow_targets=[self.mesh,self.material],execute=True,unreal=self.ue);args.update(changes);return self.module().run(self.m,**args)
 def mutations(self):return [c for c in self.calls if c[0] in ('import','reimport','save')]
 def change_source(self):
  v=triangle();v['asset']['generator']='SYNTHETIC CHANGE';self.source.write_text(json.dumps(v));self.m['sha256']=self.sha(self.source)
 def test_real_import_branch_calls_documented_signature_and_persists_receipt(self):
  rc,out=self.run_import();self.assertEqual(rc,0,out);self.assertEqual(out['action'],'IMPORT');self.assertEqual(out['runtime_verification'],'UNVERIFIED')
  call=next(c for c in self.calls if c[0]=='import');self.assertEqual(call[1][0],self.scope);self.assertEqual(call[1][1],str(self.source));params=call[1][2]
  self.assertFalse(params.replace_existing);self.assertFalse(params.follow_redirectors);self.assertTrue(params.is_automated);self.assertEqual(params.override_pipelines,[('SOFT',self.pipeline+'.StaticFixture')])
  ledger=json.loads(self.ledger.read_text());self.assertIsNone(ledger['pending']);self.assertEqual(len(ledger['history']),1);self.assertFalse(out['asset_quality_pass'])
 def test_dry_run_zero_unreal_calls_and_zero_writes(self):
  before=self.ledger.read_bytes();rc,out=self.run_import(execute=False);self.assertEqual(rc,0,out);self.assertEqual(self.calls,[]);self.assertEqual(self.ledger.read_bytes(),before);self.assertFalse(self.file_for(self.mesh).exists())
 def test_second_identical_current_observation_noop_zero_mutators(self):
  self.assertEqual(self.run_import()[0],0);self.calls.clear();rc,out=self.run_import();self.assertEqual(rc,0,out);self.assertEqual(out['action'],'NOOP');self.assertEqual(self.mutations(),[]);self.assertTrue(self.calls)
 def test_changed_bytes_same_source_requires_reimport_optin(self):
  self.assertEqual(self.run_import()[0],0);self.change_source();self.calls.clear();self.assertEqual(self.run_import()[0],3);self.assertEqual(self.mutations(),[])
  rc,out=self.run_import(allow_reimport=True);self.assertEqual(rc,0,out);self.assertEqual(out['action'],'REIMPORT');self.assertTrue(any(c[0]=='reimport' for c in self.calls));self.assertFalse(any(c[0]=='import' for c in self.calls));self.assertEqual(len(json.loads(self.ledger.read_text())['history']),2)
 def test_missing_ledger_corrupt_or_pending_no_mutation(self):
  for value in ('','{}','{'):
   self.ledger.write_text(value);self.calls.clear();self.assertEqual(self.run_import()[0],3);self.assertEqual(self.mutations(),[])
 def test_source_hash_and_bad_metadata_preflight_no_api_write(self):
  self.m['sha256']='0'*64;rc,out=self.run_import();self.assertEqual(rc,1,out);self.assertEqual(out['status'],'FAIL');self.assertEqual(self.calls,[])
 def test_unsupported_source_skeletal_and_batch_rejected_before_api(self):
  for key,val in [('skins',[]),('animations',[]),('extensionsUsed',[])]:
   v=triangle();v[key]=val;self.source.write_text(json.dumps(v));self.m['sha256']=self.sha(self.source);self.assertEqual(self.run_import()[0],3);self.assertEqual(self.calls,[])
  self.source.write_text(json.dumps(triangle()));self.m['sha256']=self.sha(self.source);self.m['items']=[{}];self.assertEqual(self.run_import()[0],3);self.assertEqual(self.calls,[])
 def test_explicit_exact_project_source_target_and_marker(self):
  for change in ({'allow_project':self.root},{'allow_source':self.root},{'allow_targets':[self.mesh,self.material+'Other']}):
   self.assertNotEqual(self.run_import(**change)[0],0);self.assertEqual(self.mutations(),[])
  marker=self.root/'.ccgs-fixture.json';value=json.loads(marker.read_text());value['isolated']=False;marker.write_text(json.dumps(value));self.assertEqual(self.run_import()[0],3)
 def test_wrong_active_project_unknown_api_or_pipeline_no_mutation(self):
  self.ue.Paths.get_project_file_path=lambda:str(self.root/'Other.uproject');self.assertEqual(self.run_import()[0],3);self.assertEqual(self.calls,[])
  self.ue.Paths.get_project_file_path=lambda:str(self.project);self.ue.EditorAssetLibrary.save_loaded_asset=None;self.assertEqual(self.run_import()[0],3);self.assertEqual(self.mutations(),[])
 def test_pipeline_settings_or_hash_mismatch_no_mutation(self):
  self.pipe.props['mesh_pipeline'].props['import_skeletal_meshes']=True;self.assertEqual(self.run_import()[0],3);self.assertEqual(self.mutations(),[])
 def test_missing_postcheck_class_api_rejected_before_import(self):
  self.ue.Material=type('MissingAPI',(),dict(get_editor_property=lambda *args:None))
  rc,out=self.run_import();self.assertEqual(rc,3,out);self.assertEqual(self.mutations(),[])
 def test_force_mesh_conversion_unsupported_before_write(self):
  self.pipe.props['common_meshes_properties'].props['force_all_mesh_as_type']='SKELETAL'
  rc,out=self.run_import();self.assertEqual(rc,3,out);self.assertEqual(self.mutations(),[])
 def test_source_control_enabled_rejects_before_import_or_checkout(self):
  self.ue.SourceControl.is_enabled=lambda:True
  rc,out=self.run_import();self.assertEqual(rc,3,out);self.assertEqual(self.mutations(),[])
 def test_pie_or_unknown_play_state_prevents_mutations(self):
  self.ue.EditorLevelLibrary.get_pie_worlds=lambda include_dedicated_server:[object()]
  rc,out=self.run_import();self.assertEqual(rc,3,out);self.assertEqual(self.mutations(),[])
 def test_pipeline_cannot_also_be_a_proposed_output(self):
  self.scope='/Game/CCGSTest/Pipelines';self.mesh=self.scope+'/StaticMeshes/SM_Fixture';self.material=self.scope+'/Materials/FixtureMaterial'
  destination=self.file_for(self.mesh);destination.parent.mkdir(parents=True,exist_ok=True);self.pfile.rename(destination)
  self.m.update(fixture_id='Pipelines',scope=self.scope,mesh=self.mesh,material=self.material);self.m['pipeline']['asset']=self.mesh
  marker=json.loads((self.root/'.ccgs-fixture.json').read_text());marker.update(fixture_id='Pipelines',scope=self.scope,mesh=self.mesh,material=self.material,pipeline=self.m['pipeline']);(self.root/'.ccgs-fixture.json').write_text(json.dumps(marker))
  data=json.loads(self.ledger.read_text());data['context'].update(fixture_id='Pipelines',scope=self.scope);self.ledger.write_text(json.dumps(data))
  rc,out=self.run_import(execute=False);self.assertEqual(rc,3,out);self.assertEqual(self.calls,[])
 def test_existing_unowned_game_or_disk_asset_no_overwrite(self):
  self.objects[self.mesh]=StaticMesh(self.mesh);self.assertEqual(self.run_import()[0],3);self.assertEqual(self.mutations(),[])
  del self.objects[self.mesh];self.helper.wf('Content/Foreign.uasset','SYNTHETIC');self.assertEqual(self.run_import()[0],3);self.assertEqual(self.mutations(),[])
 def test_noop_requires_current_metadata_and_current_disk_hashes(self):
  self.assertEqual(self.run_import()[0],0);self.calls.clear();self.objects[self.mesh].props['lods']=2;self.assertEqual(self.run_import()[0],3);self.assertEqual(self.mutations(),[])
  self.objects[self.mesh].props['lods']=1;self.file_for(self.material).write_text('SYNTHETIC external change');self.assertEqual(self.run_import()[0],3);self.assertEqual(self.mutations(),[])
 def test_expected_asset_missing_stale_receipt_conflict(self):
  self.assertEqual(self.run_import()[0],0);self.calls.clear();del self.objects[self.mesh];self.assertEqual(self.run_import()[0],3);self.assertEqual(self.mutations(),[])
 def test_reimport_wrong_previous_source_no_mutation(self):
  self.assertEqual(self.run_import()[0],0);self.change_source();self.calls.clear();self.manager.can_reimport=lambda o:[str(self.root/'Elsewhere.gltf')];self.assertEqual(self.run_import(allow_reimport=True)[0],3);self.assertEqual(self.mutations(),[])
 def test_receipt_source_hash_must_bind_to_fingerprint(self):
  self.assertEqual(self.run_import()[0],0);data=json.loads(self.ledger.read_text());data['history'][-1]['source_sha256']='0'*64;self.ledger.write_text(json.dumps(data));self.calls.clear()
  rc,out=self.run_import();self.assertEqual(rc,3,out);self.assertEqual(self.mutations(),[])
 def test_noop_wrong_current_reimport_source_is_conflict(self):
  self.assertEqual(self.run_import()[0],0);self.calls.clear();self.manager.can_reimport=lambda obj:[str(self.root/'Foreign.gltf')]
  rc,out=self.run_import();self.assertEqual(rc,3,out);self.assertEqual(self.mutations(),[])
 def test_success_clears_partial_uncertainty_flag(self):
  rc,out=self.run_import();self.assertEqual(rc,0,out);self.assertFalse(out['partial_side_effects_possible'])
 def test_source_size_rejected_before_hash_or_buffer_read(self):
  with self.source.open('r+b') as f:f.truncate(8*1024*1024+1)
  module=self.module()
  with patch.object(module,'filehash',side_effect=AssertionError('must check cap first')) as hasher:
   rc,out=module.run(self.m,root=self.root,allow_project=self.project,allow_source=self.source,allow_targets=[self.mesh,self.material],execute=True,unreal=self.ue)
   self.assertEqual(rc,3,out);self.assertEqual(hasher.call_count,0);self.assertEqual(self.calls,[])
 def test_source_change_during_api_preflight_prevents_first_write(self):
  def changed(*a,**k):self.source.write_text('SYNTHETIC CHANGED DURING PREFLIGHT');return True
  self.manager.can_translate_source_data=changed;rc,out=self.run_import();self.assertEqual(rc,3,out);self.assertEqual(self.mutations(),[]);self.assertIsNone(json.loads(self.ledger.read_text())['pending'])
 def test_source_and_content_symlink_or_case_rejected(self):
  self.source.rename(self.source.with_name('original.gltf'));self.source.symlink_to(self.source.with_name('original.gltf'))
  rc,out=self.run_import();self.assertNotEqual(rc,0,out);self.assertEqual(self.calls,[])
 def test_changed_pipeline_bytes_or_version_not_silent_reimport(self):
  self.assertEqual(self.run_import()[0],0);self.calls.clear();self.pfile.write_text('SYNTHETIC CHANGED PIPELINE')
  self.assertEqual(self.run_import()[0],3);self.assertEqual(self.mutations(),[])
 def test_history_corrupt_metadata_is_not_ignored(self):
  self.assertEqual(self.run_import()[0],0);self.change_source();self.assertEqual(self.run_import(allow_reimport=True)[0],0)
  data=json.loads(self.ledger.read_text());data['history'][0]['observation']['metadata']['lods']=True;self.ledger.write_text(json.dumps(data));self.calls.clear()
  rc,out=self.run_import();self.assertEqual(rc,3,out);self.assertEqual(self.mutations(),[])
 def test_custom_nested_pipeline_is_not_an_allowed_standard_pipeline(self):
  class UnknownPipeline(Obj):pass
  old=self.pipe.props['mesh_pipeline'];self.pipe.props['mesh_pipeline']=UnknownPipeline(**old.props)
  rc,out=self.run_import();self.assertEqual(rc,3,out);self.assertEqual(self.mutations(),[])
 def test_post_save_metadata_changed_retains_partial_recovery(self):
  save=self.ue.EditorAssetLibrary.save_loaded_asset
  def changed(obj,**kw):
   result=save(obj,**kw);self.objects[self.mesh].props['lods']=2;return result
  self.ue.EditorAssetLibrary.save_loaded_asset=changed
  rc,out=self.run_import();self.assertEqual(rc,3,out);self.assertTrue(out['partial_side_effects_possible']);self.assertEqual(json.loads(self.ledger.read_text())['history'],[])
 def test_stage1_export_bridge_uses_observed_actual_mesh_only(self):
  rc,out=self.run_import();self.assertEqual(rc,0,out);self.assertIn('mesh_metadata_report',out)
  exported=out['mesh_metadata_report'];self.assertTrue(exported['complete']);self.assertEqual(exported['enumerated'],1);self.assertEqual(exported['exported'],1);self.assertEqual(exported['assets'][0]['material_slots'],[self.material+'.FixtureMaterial'])
 def test_exception_partial_recovery_no_success_receipt_or_delete(self):
  self.failure='raise';rc,out=self.run_import();self.assertEqual(rc,3,out);self.assertTrue(out['partial_side_effects_possible']);self.assertTrue(out['recovery']);self.assertTrue(json.loads(self.ledger.read_text())['pending']);self.assertEqual(json.loads(self.ledger.read_text())['history'],[])
  self.calls.clear();self.assertEqual(self.run_import()[0],3);self.assertEqual(self.mutations(),[])
 def test_unexpected_outputs_slots_lod_nanite_and_save_failure_partial(self):
  # Each subcase gets a fresh isolated fixture and no real engine.
  for failure in ('extra','slot','null','lod','nanite','none','save'):
   case=FixtureTests();case.setUp();self.addCleanup(case.doCleanups);case.failure=failure
   rc,out=case.run_import();self.assertEqual(rc,3,(failure,out));self.assertTrue(out['partial_side_effects_possible']);self.assertEqual(json.loads(case.ledger.read_text())['history'],[])
 def test_intent_write_failure_prevents_first_unreal_mutation(self):
  module=self.module()
  with patch.object(module.store.Store,'intent',side_effect=OSError('SYNTHETIC disk full')):
   self.assertEqual(self.run_import()[0],3);self.assertEqual(self.mutations(),[])
 def test_receipt_write_failure_preserves_pending_and_recovery(self):
  module=self.module()
  with patch.object(module.store.Store,'complete',side_effect=OSError('SYNTHETIC receipt disk full')):
   rc,out=self.run_import();self.assertEqual(rc,3,out);self.assertTrue(out['partial_side_effects_possible']);self.assertTrue(json.loads(self.ledger.read_text())['pending'])
if __name__=='__main__':unittest.main(verbosity=2)
