"""Review I2/I3/M2: real local bytes/store; recording FAKE UE, never real UE."""
import json,os,unittest
from unittest.mock import patch
import test_ue_fixture_import as fixtures

DEVICES=['CON','PRN','AUX','NUL']+['COM'+str(i) for i in range(1,10)]+['LPT'+str(i) for i in range(1,10)]

class Review5bTests(unittest.TestCase):
 def fresh(self):
  c=fixtures.FixtureTests();c.setUp();self.addCleanup(c.doCleanups);return c
 def identities(self,c,*,fixture=None,slot=None):
  if fixture is not None:
   c.scope='/Game/CCGSTest/'+fixture;c.mesh=c.scope+'/StaticMeshes/SM_Fixture'
   c.m.update(fixture_id=fixture,scope=c.scope,mesh=c.mesh)
   c.context.update(fixture_id=fixture,scope=c.scope)
   data=json.loads(c.ledger.read_text());data['context']=c.context;c.ledger.write_text(json.dumps(data))
  if slot is not None:c.m['slot']=slot
  c.material=c.scope+'/Materials/'+c.m['slot'];c.m['material']=c.material
  c.pipe.props['material_pipeline'].props['asset_name']=c.m['slot']
  gltf=json.loads(c.source.read_text());gltf['materials'][0]['name']=c.m['slot'];c.source.write_text(json.dumps(gltf));c.m['sha256']=c.sha(c.source)
  marker=json.loads((c.root/'.ccgs-fixture.json').read_text())
  marker.update({key:c.m[key] for key in ('fixture_id','scope','mesh','material','source','pipeline')})
  (c.root/'.ccgs-fixture.json').write_text(json.dumps(marker))
 def rename_or_skip(self,src,new):
  # Win32 reserves device basenames (CON, PRN, AUX, NUL, COM1-9, LPT1-9, also with a trailing space or superscript
  # digit) in every directory, so a file with such a name cannot be created on Windows and the on-disk variant is
  # untestable there. The same names stay covered on Windows by the manifest-only identity tests. On POSIX the
  # rename must succeed and the full preflight check runs; any rename failure there is still an error.
  try:src.rename(new)
  except OSError as e:
   if os.name=='nt':self.skipTest('Windows cannot create reserved device name %r (%s)'%(new.name,e.__class__.__name__))
   raise
 def rejected_preflight(self,c,**kw):
  before=c.ledger.read_bytes();tree={p.name:p.read_bytes() for p in c.store.iterdir() if p.is_file()}
  module=c.module()
  with patch.object(module.store.Store,'intent',side_effect=AssertionError('preflight must not write intent')) as intent,patch.object(module.store.Store,'update',side_effect=AssertionError('preflight must not update journal')) as update:
   rc,out=c.run_import(**kw)
   self.assertEqual(intent.call_count,0);self.assertEqual(update.call_count,0)
  self.assertNotEqual(rc,0,out);self.assertEqual(c.mutations(),[]);self.assertEqual(c.ledger.read_bytes(),before)
  self.assertEqual({p.name:p.read_bytes() for p in c.store.iterdir() if p.is_file()},tree)
  self.assertFalse(out['partial_side_effects_possible']);return rc,out
 def partial(self,c,**kw):
  rc,out=c.run_import(**kw);self.assertNotEqual(rc,0,out);self.assertTrue(out['partial_side_effects_possible'])
  data=json.loads(c.ledger.read_text());self.assertEqual(data['history'],[]);self.assertTrue(data['pending']);self.assertTrue(out['recovery'])
  self.assertNotIn('receipt_id',out);self.assertEqual(sum(v[0]=='import' for v in c.calls),1)
  c.calls.clear();self.rejected_preflight(c);return rc,out
 def add_after_save(self,c,*,registered=True,extra=None):
  extra=extra or c.scope+'/Materials/M_Unexpected';save=c.ue.EditorAssetLibrary.save_loaded_asset
  def injecting(obj,**kw):
   result=save(obj,**kw)
   if registered:c.objects[extra]=fixtures.Material(extra)
   else:c.loaded_extra[:]=[fixtures.Material(extra)]
   return result
  c.ue.EditorAssetLibrary.save_loaded_asset=injecting;return extra
 def test_i2_review_repro_registered_unsaved_material_after_save(self):
  c=self.fresh();extra=self.add_after_save(c);self.partial(c);self.assertIn(extra,c.objects);self.assertFalse(c.file_for(extra).exists())
 def test_i2_unregistered_unsaved_material_not_in_registry(self):
  c=self.fresh();extra=self.add_after_save(c,registered=False);self.partial(c);self.assertNotIn(extra,c.objects);self.assertFalse(c.file_for(extra).exists())
 def test_i2_unsaved_outside_selected_fixture_is_not_hidden(self):
  c=self.fresh();self.add_after_save(c,registered=False,extra='/Game/CCGSTest/Other/M_Unexpected');self.partial(c)
 def test_i2_inventory_after_stage1_export_before_receipt(self):
  c=self.fresh();module=c.module();export=module.build_report
  def injecting(*a,**k):
   result=export(*a,**k);c.loaded_extra.append(fixtures.Material(c.scope+'/Materials/M_Late'));return result
  with patch.object(c,'module',return_value=module),patch.object(module,'build_report',side_effect=injecting):self.partial(c)
 def test_i2_unknown_object_in_expected_package_is_not_asset_closure(self):
  c=self.fresh();save=c.ue.EditorAssetLibrary.save_loaded_asset
  def injecting(obj,**kw):
   result=save(obj,**kw);extra=fixtures.Obj();extra.get_path_name=lambda:c.material+'.Unknown';c.loaded_extra[:]=[extra];return result
  c.ue.EditorAssetLibrary.save_loaded_asset=injecting;self.partial(c)
 def test_i2_pending_interchange_after_save_is_partial(self):
  c=self.fresh();save=c.ue.EditorAssetLibrary.save_loaded_asset
  def pending(obj,**kw):
   result=save(obj,**kw);c.manager.is_interchange_active=lambda:True;return result
  c.ue.EditorAssetLibrary.save_loaded_asset=pending;self.partial(c)
 def test_i2_dirty_package_after_true_save_is_partial(self):
  c=self.fresh();save=c.ue.EditorAssetLibrary.save_loaded_asset
  def pending(obj,**kw):
   result=save(obj,**kw);c.ue_dirty[:]=[fixtures.Package(c.material)];return result
  c.ue.EditorAssetLibrary.save_loaded_asset=pending;self.partial(c)
 def test_i2_unknown_or_missing_loaded_inventory_prevents_intent(self):
  for iterator in (None,lambda cls:None,lambda cls:[None],lambda cls:iter(())):
   with self.subTest(iterator=iterator):
    c=self.fresh();c.ue.ObjectIterator=iterator;self.rejected_preflight(c)
 def test_i2_post_save_iterator_must_include_known_loaded_outputs(self):
  c=self.fresh();save=c.ue.EditorAssetLibrary.save_loaded_asset
  def incomplete(obj,**kw):
   result=save(obj,**kw);c.ue.ObjectIterator=lambda cls:iter([c.pipe]);return result
  c.ue.EditorAssetLibrary.save_loaded_asset=incomplete;self.partial(c)
 def test_i2_loading_registry_prevents_intent(self):
  c=self.fresh();c.registry_loading=True;self.rejected_preflight(c)
 def test_i2_unknown_dirty_inventory_prevents_intent(self):
  c=self.fresh();c.ue_dirty=None;self.rejected_preflight(c)
 def test_i3_devices_slot_and_fixture_before_intent_including_dry_run(self):
  for name in DEVICES:
   for field in ('slot','fixture'):
    for execute in (False,True):
     with self.subTest(name=name,field=field,execute=execute):
      c=self.fresh();self.identities(c,**{field:name});self.rejected_preflight(c,execute=execute);self.assertEqual(c.calls,[])
 def test_i3_case_extensions_spaces_dots_and_unsafe_components(self):
  for name in ('con','pRn','aUx','nul','Com1','lPt9','CON.txt','PRN.','NUL ','AUX..','COM1.bin','LPT9.txt','Good.','Good ','bad:name','../Escape','bad\\name'):
   for field in ('slot','fixture'):
    with self.subTest(name=name,field=field):
     c=self.fresh();self.identities(c,**{field:name});self.rejected_preflight(c,execute=False);self.rejected_preflight(c);self.assertEqual(c.calls,[])
 def test_i3_missing_future_parent_case_alias_or_symlink(self):
  for mode in ('case','both-case','symlink','file'):
   with self.subTest(mode=mode):
    c=self.fresh();parent=c.root/'Content/CCGSTest'/c.m['fixture_id']
    if mode=='case':parent.with_name(parent.name.lower()).mkdir()
    elif mode=='both-case':
     parent.mkdir()
     # A case-insensitive filesystem (Windows NTFS, default macOS APFS) cannot hold two case-variant siblings;
     # the single-alias 'case' mode still runs there. Case-sensitive filesystems (Linux CI) run this mode fully.
     if parent.with_name(parent.name.lower()).exists():self.skipTest('case-insensitive filesystem: case-variant sibling directories cannot coexist')
     parent.with_name(parent.name.lower()).mkdir()
    elif mode=='symlink':parent.symlink_to(c.root/'SourceArt',target_is_directory=True)
    else:parent.write_text('SYNTHETIC non-directory')
    self.rejected_preflight(c,execute=False);self.rejected_preflight(c)
 def test_i3_source_pipeline_project_portability_preflight(self):
  for kind in ('source','pipeline','project'):
   for name in ('CON','pRn','AUX.txt','NUL ','COM1','lPt9'):
    with self.subTest(kind=kind,name=name):
     c=self.fresh()
     if kind=='source':
      new=c.root/'SourceArt'/(name+'.gltf');self.rename_or_skip(c.source,new);c.source=new;c.m['source']=new.relative_to(c.root).as_posix()
     elif kind=='project':
      new=c.root/(name+'.uproject');self.rename_or_skip(c.project,new);c.project=new;c.m['project']=new.name
     else:
      package='/Game/CCGSTest/Pipelines/'+name;new=c.file_for(package);self.rename_or_skip(c.pfile,new);c.pfile=new;c.m['pipeline']['asset']=package
     self.rejected_preflight(c,execute=False);self.rejected_preflight(c);self.assertEqual(c.calls,[])
 def test_i3_receipt_path_or_prefix_corruption_zero_new_mutators(self):
  for field in ('source','pipeline','files','slot'):
   with self.subTest(field=field):
    c=self.fresh();self.assertEqual(c.run_import()[0],0);data=json.loads(c.ledger.read_text());receipt=data['history'][0]
    if field=='source':receipt['source']='SourceArt/CON.gltf'
    elif field=='pipeline':receipt['pipeline']['asset']='/Game/CCGSTest/Pipelines/PRN'
    elif field=='files':receipt['observation']['files']['Content/CCGSTest/NUL/Mesh.uasset']='0'*64
    else:receipt['observation']['metadata']['slots'][0]['material']='/Game/CCGSTest/Fixture/Materials/AUX.AUX'
    c.ledger.write_text(json.dumps(data));c.calls.clear();self.rejected_preflight(c,execute=False);self.rejected_preflight(c);self.assertEqual(c.calls,[])
 def test_i3_windows_device_basename_space_before_extension(self):
  # Win32 device matching trims a basename space before the extension too.
  for name in ('CON ', 'pRn ', 'AUX ', 'NUL ', 'COM1 ', 'LPT9 ', 'COM¹', 'LPT²'):
   for field in ('source','project'):
    with self.subTest(name=name,field=field):
     c=self.fresh()
     if field=='source':
      new=c.source.with_name(name+'.gltf');self.rename_or_skip(c.source,new);c.source=new;c.m['source']=new.relative_to(c.root).as_posix()
     else:
      new=c.project.with_name(name+'.uproject');self.rename_or_skip(c.project,new);c.project=new;c.m['project']=new.name;c.context['project']=str(new)
      data=json.loads(c.ledger.read_text());data['context']=c.context;c.ledger.write_text(json.dumps(data))
     marker=json.loads((c.root/'.ccgs-fixture.json').read_text());marker.update(source=c.m['source'],project=c.m['project']);(c.root/'.ccgs-fixture.json').write_text(json.dumps(marker))
     self.rejected_preflight(c,execute=False);self.rejected_preflight(c);self.assertEqual(c.calls,[])
 def test_i3_portable_ue_package_and_object_refs_remain_valid(self):
  for name in ('CONductor','SM_CON','COM10','LPT10','auxiliary','NUL_Asset','PRN2'):
   with self.subTest(name=name):
    c=self.fresh();self.identities(c,fixture=name,slot=name)
    self.assertEqual(c.run_import(execute=False)[0],0)
    rc,out=c.run_import();self.assertEqual(rc,0,out);self.assertEqual(out['observation']['metadata']['slots'][0]['material'],c.material+'.'+name)
    c.calls.clear();rc,out=c.run_import();self.assertEqual(rc,0,out);self.assertEqual(out['action'],'NOOP');self.assertEqual(c.mutations(),[])
 def test_i2_known_loaded_package_and_nested_objects_are_not_extra_assets(self):
  c=self.fresh();sub=fixtures.Obj();sub.get_path_name=lambda:c.pipeline+'.StaticFixture:MeshPipeline.Inner'
  c.loaded_extra.extend([fixtures.Package(c.pipeline),sub]);rc,out=c.run_import();self.assertEqual(rc,0,out)
 def test_m2_first_receipt_checks_actual_import_source(self):
  c=self.fresh();c.manager.can_reimport=lambda obj:[str(c.root/'Foreign.gltf')];self.partial(c)
 def test_m2_unknown_post_save_source_array_retains_pending(self):
  for value in (None,True,False,[],['relative.gltf'],['/one.gltf','/two.gltf']):
   with self.subTest(value=value):
    c=self.fresh();c.manager.can_reimport=lambda obj:value;self.partial(c)

if __name__=='__main__':unittest.main(verbosity=2)
