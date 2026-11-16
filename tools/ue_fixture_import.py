"""Experimental static-only isolated-fixture Interchange executor.

Actual documented mutators are opt-in. RUNTIME UNVERIFIED. No engine startup,
rig/skin/animation support, slot setters, deletion or global project mutation.
"""
import copy,hashlib,json,re,stat,time,uuid
from pathlib import Path
import asset_provenance as provenance
import ue_import_manifest as common
import gltf_static_fixture as gltf
import fixture_store as store
from ue_metadata_export import build_report

check=common.require
PROFILE='embedded-static-gltf-v1'
FIELDS={'schema','version','profile','fixture_id','project','scope','source','sha256','mesh','material','slot','pipeline'}
MESH_SETTINGS=dict(import_static_meshes=True,import_skeletal_meshes=False,import_geometry_caches=False,import_morph_targets=False,combine_static_meshes=True,build_nanite=False,collision=False,create_physics_asset=False,update_skeleton_reference_pose=False)
ANIM_SETTINGS=dict(import_animations=False,delete_existing_custom_attribute_curves=False,delete_existing_morph_target_curves=False,delete_existing_non_curve_custom_attributes=False)

def ref(package):return package+'.'+package.rsplit('/',1)[-1]
def disk(root,package):return root/'Content'/(package.removeprefix('/Game/')+'.uasset')
def filehash(path):return store.sha(path)
def method(obj,key):
 f=getattr(obj,key,None);check(callable(f),'missing API: '+key);return f

def ledger_read(directory,context):
 data=store.read(directory/'ledger.json');common.fields(data,{'schema','version','context','pending','history'},'ledger')
 check(data['schema']=='ccgs.fixture-ledger' and type(data['version']) is int and data['version']==1 and data['context']==context,'unknown/foreign ledger')
 check(data['pending'] is None and type(data['history']) is list,'pending/corrupt operation; manual recovery required')
 previous=-1;ids=set()
 for r in data['history']:
  common.fields(r,{'receipt_id','recorded_at','status','source','source_sha256','pipeline','fingerprint','observation'},'receipt')
  check(common.token(r['receipt_id']) and r['receipt_id'] not in ids,'receipt identity collision');ids.add(r['receipt_id'])
  check(common.integer(r['recorded_at']) and previous<=r['recorded_at']<=int(time.time()),'receipt chronology');previous=r['recorded_at']
  check(r['status']=='observed' and common.hexdigest(r['source_sha256']) and common.hexdigest(r['fingerprint']),'unknown receipt state')
  common.fields(r['observation'],{'metadata','files'},'receipt observation')
 return data

def files_in_content(root,allowed,required):
 content=common.local(root,'Content');check(content.is_dir(),'Content unavailable')
 found={}
 for p in content.rglob('*'):
  check(not p.is_symlink(),'Content symlink boundary')
  if p.is_dir():continue
  relative=p.relative_to(root).as_posix();canonical=common.local(root,relative)
  check(p.suffix in ('.uasset','.uexp','.ubulk','.uptnl'),'unsupported Content file')
  package='/Game/'+p.relative_to(content).with_suffix('').as_posix()
  check(package in allowed,'unowned/out-of-scope Content file: '+relative)
  found[relative]=filehash(canonical)
 for package in required:check(disk(root,package).relative_to(root).as_posix() in found,'expected asset file missing')
 return found

def future_file(root,relative):
 # Same portable policy as observed files, but missing outputs are intentional.
 # Validate every existing ancestor (including case aliases), never mkdir/resolve
 # through links or assume a missing leaf makes an existing parent safe.
 provenance.relative(relative)
 for part in relative.split('/'):
  check(re.fullmatch(r'(?:CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³])',part.split('.')[0].rstrip(' '),re.I) is None,'unsafe/nonportable Windows device basename')
 path=provenance.local(root,relative);parent=root;parts=relative.split('/')
 for i,part in enumerate(parts):
  if parent.exists():
   check(parent.is_dir(),'future output parent is not a directory')
   names=[p.name for p in parent.iterdir()]
   check(part in names or not any(provenance.folded(part)==provenance.folded(n) for n in names),'future path case/normalization mismatch: '+relative)
  parent=parent/part
  if i<len(parts)-1 and parent.exists():check(parent.is_dir(),'future output parent is not a directory')
 return path

def prepare(m,root,allow_project,allow_source,allow_targets):
 common.fields(m,FIELDS,'fixture manifest')
 check(m['schema']=='ccgs.static-fixture-import' and type(m['version']) is int and m['version']==1 and m['profile']==PROFILE,'unsupported static fixture manifest')
 check(common.token(m['fixture_id']) and m['scope']=='/Game/CCGSTest/'+m['fixture_id'],'exact fixture scope required')
 root,project=common.context(root,Path(root)/m['project'],allow_project,m['scope'])
 check(common.local(root,m['project'])==project,'project identity')
 future_file(root,m['project'])
 check(m['mesh']==m['scope']+'/StaticMeshes/SM_Fixture' and m['material']==m['scope']+'/Materials/'+m['slot'] and common.token(m['slot']),'unsupported exact fixture targets')
 for package in (m['mesh'],m['material']):
  check(common.package(package),'canonical UE package required')
  future_file(root,disk(root,package).relative_to(root).as_posix())
 check(type(allow_targets) in (list,tuple) and len(allow_targets)==2 and set(allow_targets)=={m['mesh'],m['material']},'exact target allowlist required',2)
 check(type(m['source']) is str and m['source'].startswith('SourceArt/') and m['source'].endswith('.gltf'),'source format/boundary')
 future_file(root,m['source'])
 source=common.local(root,m['source']);check(Path(allow_source).is_absolute() and Path(allow_source)==source and not Path(allow_source).is_symlink(),'exact canonical source opt-in required',2)
 check(0<source.stat().st_size<=gltf.MAX_BYTES,'source byte cap/empty input before hashing')
 check(common.hexdigest(m['sha256']) and filehash(source)==m['sha256'],'source hash mismatch',1)
 with source.open('rb') as stream:source_bytes=stream.read(gltf.MAX_BYTES+1)
 parsed=gltf.inspect_bytes(source_bytes);check(hashlib.sha256(source_bytes).hexdigest()==m['sha256'],'source changed between hash and inspection')
 check(parsed['mesh']==m['mesh'].rsplit('/',1)[1] and parsed['slot']==m['slot'],'source mesh/slot differs from selected outputs')
 common.fields(m['pipeline'],{'asset','version','sha256'},'pipeline')
 pipeline=m['pipeline'];check(len({pipeline['asset'].casefold(),m['mesh'].casefold(),m['material'].casefold()})==3,'pipeline/output alias conflict')
 check(common.package(pipeline['asset']) and pipeline['asset'].startswith('/Game/CCGSTest/Pipelines/') and common.token(pipeline['version']) and common.hexdigest(pipeline['sha256']),'pipeline identity/version/hash')
 future_file(root,disk(root,pipeline['asset']).relative_to(root).as_posix())
 pipeline_file=common.local(root,disk(root,pipeline['asset']).relative_to(root).as_posix());check(filehash(pipeline_file)==pipeline['sha256'],'pipeline hash mismatch')
 expected=dict(schema='ccgs.fixture-optin',version=1,isolated=True,acknowledge_partial=True,fixture_id=m['fixture_id'],project=m['project'],scope=m['scope'],source=m['source'],mesh=m['mesh'],material=m['material'],pipeline=pipeline)
 marker=common.loads(common.local(root,'.ccgs-fixture.json').read_text())
 check(type(marker) is dict and marker==expected and marker['isolated'] is True and marker['acknowledge_partial'] is True and type(marker['version']) is int,'explicit isolated-fixture/partial-risk marker required')
 directory=common.local(root,'.ccgs-import');check(directory.is_dir(),'existing store required')
 context=dict(project=str(project),fixture_id=m['fixture_id'],scope=m['scope']);data=ledger_read(directory,context)
 allowed={pipeline['asset'],m['mesh'],m['material']};required={pipeline['asset']}|({m['mesh'],m['material']} if data['history'] else set())
 files=files_in_content(root,allowed,required)
 if not data['history']:check(set(files)=={pipeline_file.relative_to(root).as_posix()},'unowned initial target file')
 # Previously approved source/profile must remain the same for this executor.
 for receipt in data['history']:
  check(receipt['source']==m['source'] and receipt['pipeline']==pipeline,'source path/pipeline change unsupported; no implicit retarget')
  check(receipt['fingerprint']==common.digest(dict(m,sha256=receipt['source_sha256'])),'receipt source hash/fingerprint binding mismatch')
  meta=receipt['observation']['metadata'];common.fields(meta,{'kind','lods','nanite','slots','vertices'},'historical metadata')
  check(meta['kind']=='StaticMesh' and type(meta['lods']) is int and meta['lods']==1 and meta['nanite'] is False and type(meta['vertices']) is int and meta['vertices']>0 and meta['slots']==[dict(name=m['slot'],material=ref(m['material']))],'invalid historical metadata')
  oldfiles=receipt['observation']['files'];check(type(oldfiles) is dict,'invalid historical files')
  for name,sha in oldfiles.items():
   future_file(root,name);path=Path(name)
   check(name.startswith('Content/') and path.suffix in ('.uasset','.uexp','.ubulk','.uptnl') and '/Game/'+path.relative_to('Content').with_suffix('').as_posix() in allowed and common.hexdigest(sha),'invalid historical file coverage')
  check(all(disk(root,p).relative_to(root).as_posix() in oldfiles for p in allowed),'incomplete historical file coverage')
 rc,audit=provenance.audit(root);check(rc==0,'provenance preflight: '+audit.get('reason','unavailable'),1 if rc==1 else 3)
 return root,project,source,pipeline_file,parsed,directory,context,data,files

def checked_properties(obj,expected):
 getter=method(obj,'get_editor_property')
 for key,value in expected.items():
  actual=getter(key);check(type(actual) is type(value) and actual==value,'unsafe/unknown pipeline setting: '+key)

def surface(ue,project):
 library=getattr(ue,'EditorAssetLibrary',None);manager_class=getattr(ue,'InterchangeManager',None)
 for name in ('list_assets','load_asset','save_loaded_asset'):method(library,name)
 for name in ('get_interchange_manager_scripted','create_source_data'):method(manager_class,name)
 pie_worlds=method(getattr(ue,'EditorLevelLibrary',None),'get_pie_worlds')
 source_control=method(getattr(ue,'SourceControl',None),'is_enabled')
 for name in ('ObjectIterator','Object','Package','get_editor_subsystem','ImportAssetParameters','SoftObjectPath','StaticMesh','Material','StaticMaterial','MeshNaniteSettings','InterchangeGenericAssetsPipeline'):method(ue,name)
 for cls in ('StaticMesh','Material','StaticMaterial','MeshNaniteSettings','InterchangeGenericAssetsPipeline'):method(getattr(ue,cls),'get_editor_property')
 for cls in ('StaticMesh','Material','InterchangeGenericAssetsPipeline'):method(getattr(ue,cls),'get_path_name')
 method(ue.StaticMesh,'get_name')
 for cls in ('InterchangeGenericMeshPipeline','InterchangeGenericAnimationPipeline','InterchangeGenericMaterialPipeline','InterchangeGenericTexturePipeline','InterchangeGenericCommonMeshesProperties'):method(ue,cls)
 active=method(getattr(ue,'Paths',None),'get_project_file_path')();check(type(active) is str and Path(active).is_absolute() and Path(active).resolve()==project,'active editor project differs from exact fixture opt-in')
 check(list(pie_worlds(include_dedicated_server=True))==[],'PIE active/unknown; fixture import not permitted')
 check(source_control() is False,'source control must already be disabled; no checkout/network actions authorized')
 manager=manager_class.get_interchange_manager_scripted()
 for name in ('can_translate_source_data','can_reimport','import_asset','reimport_asset','is_interchange_active'):method(manager,name)
 check(manager.is_interchange_active() is False,'another Interchange operation is active')
 method(getattr(ue,'EditorLoadingAndSavingUtils',None),'get_dirty_content_packages')
 registry=method(getattr(ue,'AssetRegistryHelpers',None),'get_asset_registry')()
 method(registry,'is_loading_assets')
 subsystem=ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
 for name in ('get_lod_count','get_nanite_settings','get_number_verts'):method(subsystem,name)
 return library,manager,subsystem

def listed(library):
 paths=list(library.list_assets('/Game',recursive=True,include_folder=False));result=set()
 for p in paths:
  check(type(p) is str,'unknown asset listing');base,sep,name=p.partition('.')
  check(common.package(base) and (not sep or p==ref(base)) and base.casefold() not in {x.casefold() for x in result},'ambiguous/unbounded Game asset listing');result.add(base)
 return result

def inventory_closed(ue,library,manager,m,expected,required_loaded=()):
 # Registry/disk alone miss unsaved or not-yet-registered UObjects. Never scan,
 # flush, save, wait/retry, delete, or certify a partial/unknown enumeration.
 check(manager.is_interchange_active() is False,'pending/unknown Interchange operation')
 registry=ue.AssetRegistryHelpers.get_asset_registry()
 check(method(registry,'is_loading_assets')() is False,'initial asset registry inventory pending/unknown')
 check(listed(library)==expected,'CONFLICT: unowned/missing Game asset inventory')
 classes={m['pipeline']['asset']:ue.InterchangeGenericAssetsPipeline,m['mesh']:ue.StaticMesh,m['material']:ue.Material}
 roots=set()
 for obj in ue.ObjectIterator(ue.Object):
  path=method(obj,'get_path_name')();check(type(path) is str and path,'unknown loaded object path')
  if not path.startswith('/Game/'):continue
  package=path.split('.',1)[0]
  check(package in expected,'unexpected loaded Game object: '+path)
  if type(obj) is ue.Package:check(path==package,'unknown loaded package: '+path)
  elif path==ref(package):
   check(type(obj) is classes[package],'unknown loaded asset class: '+path);roots.add(package)
  else:
   # Valid UE subobjects use : after the root object ref; they are not separate
   # assets. Unknown package-level exports are deliberately NOT silently adopted.
   check(path.startswith(ref(package)+':') and len(path)>len(ref(package))+1,'unexpected loaded package object: '+path)
 check(set(required_loaded)|{m['pipeline']['asset']}<=roots,'incomplete loaded inventory: known loaded assets missing')
 dirty=ue.EditorLoadingAndSavingUtils.get_dirty_content_packages()
 check(dirty is not None and list(dirty)==[],'dirty/pending/unknown content packages')

def source_binding(manager,mesh,source):
 previous_files=manager.can_reimport(mesh);check(previous_files is not None,'cannot inspect current import source')
 previous_files=list(previous_files);check(len(previous_files)==1 and type(previous_files[0]) is str and Path(previous_files[0]).is_absolute() and Path(previous_files[0])==source and not Path(previous_files[0]).is_symlink(),'reimport previous source differs/unknown; no retarget')

def load_exact(library,package):
 obj=library.load_asset(ref(package));check(obj is not None and method(obj,'get_path_name')()==ref(package),'loaded redirect/foreign object');return obj

def pipeline_check(ue,library,m):
 pipe=load_exact(library,m['pipeline']['asset']);check(type(pipe) is ue.InterchangeGenericAssetsPipeline,'custom/unknown pipeline class')
 for prop,cls in (('mesh_pipeline','InterchangeGenericMeshPipeline'),('animation_pipeline','InterchangeGenericAnimationPipeline'),('material_pipeline','InterchangeGenericMaterialPipeline'),('common_meshes_properties','InterchangeGenericCommonMeshesProperties')):
  check(type(pipe.get_editor_property(prop)) is getattr(ue,cls),'custom/unknown nested pipeline: '+prop)
 check(type(pipe.get_editor_property('material_pipeline').get_editor_property('texture_pipeline')) is ue.InterchangeGenericTexturePipeline,'custom/unknown texture pipeline')
 checked_properties(pipe,dict(asset_name='SM_Fixture',asset_type_sub_folders=True,scene_name_sub_folder=False,use_source_name_for_asset=False))
 common_mesh=pipe.get_editor_property('common_meshes_properties')
 checked_properties(common_mesh,dict(auto_detect_mesh_type=False,import_lods=False,import_sockets=False))
 check(common_mesh.get_editor_property('force_all_mesh_as_type')==ue.InterchangeForceMeshType.IFMT_NONE,'mesh conversion unsupported')
 checked_properties(pipe.get_editor_property('mesh_pipeline'),MESH_SETTINGS)
 checked_properties(pipe.get_editor_property('animation_pipeline'),ANIM_SETTINGS)
 materials=pipe.get_editor_property('material_pipeline')
 checked_properties(materials,dict(import_materials=True,create_material_instance_for_parent=False,identify_duplicate_materials=False,asset_name=m['slot']))
 check(materials.get_editor_property('material_import')==ue.InterchangeMaterialImportOption.IMPORT_AS_MATERIALS,'only plain Material outputs supported')
 check(materials.get_editor_property('search_location')==ue.InterchangeMaterialSearchLocation.LOCAL,'only local material search allowed')
 checked_properties(materials.get_editor_property('texture_pipeline'),dict(import_textures=False))


def observe(ue,library,subsystem,m):
 mesh=load_exact(library,m['mesh']);mat=load_exact(library,m['material']);check(type(mesh) is ue.StaticMesh and type(mat) is ue.Material,'unexpected mesh/material class')
 slots=list(mesh.get_editor_property('static_materials'));check(len(slots)==1,'slot count changed')
 slot=slots[0];name=str(method(slot,'get_editor_property')('material_slot_name'));material=slot.get_editor_property('material_interface')
 check(name==m['slot'] and material is not None and method(material,'get_path_name')()==ref(m['material']),'slot order/name/reference missing or changed')
 lods=subsystem.get_lod_count(mesh);nanite=subsystem.get_nanite_settings(mesh).get_editor_property('enabled');vertices=subsystem.get_number_verts(mesh,0)
 check(type(lods) is int and lods==1 and nanite is False and type(vertices) is int and vertices>0,'unsupported/unknown LOD/Nanite/geometry observation')
 return dict(kind='StaticMesh',lods=lods,nanite=nanite,slots=[dict(name=name,material=ref(m['material']))],vertices=vertices),[mesh,mat]

def run(m,*,root,allow_project,allow_source,allow_targets,execute=False,allow_reimport=False,unreal=None):
 out=dict(schema='ccgs.fixture-import-result',version=1,status='NOT ASSESSED',runtime_verification='UNVERIFIED',execution='DRY RUN / NOT EXECUTED',asset_quality_pass=False,legal_verdict='NOT ASSESSED',commercial_release_authorized=False,issues=[],partial_side_effects_possible=False,recovery={})
 started=False;session=None
 try:
  check(type(execute) is bool and type(allow_reimport) is bool,'literal opt-in booleans required',2)
  root,project,source,pipeline_file,parsed,directory,context,data,files=prepare(m,root,allow_project,allow_source,allow_targets)
  fp=common.digest(m);out.update(source_metadata=parsed,action='IMPORT' if not data['history'] else ('NOOP_CANDIDATE' if data['history'][-1]['fingerprint']==fp else 'REIMPORT'))
  if not execute:out['status']='PREPARED ONLY; CURRENT EDITOR STATE NOT CHECKED';return 0,out
  if unreal is None:
   import unreal
  library,manager,subsystem=surface(unreal,project)
  pipeline_check(unreal,library,m)
  expected={m['pipeline']['asset']}|({m['mesh'],m['material']} if data['history'] else set())
  inventory_closed(unreal,library,manager,m,expected)
  before_objects=None
  if data['history']:
   actual,before_objects=observe(unreal,library,subsystem,m)
   check(data['history'][-1]['observation']==dict(metadata=actual,files=files),'CONFLICT: current metadata/bytes differ from receipt')
   source_binding(manager,before_objects[0],source)
   inventory_closed(unreal,library,manager,m,expected,expected)
   if data['history'][-1]['fingerprint']==fp:out.update(action='NOOP',status='CURRENT OBSERVATIONS CONFORM; RUNTIME UNVERIFIED',execution='READ ONLY; NO MUTATORS');return 0,out
   check(allow_reimport,'changed source requires explicit reimport opt-in')
  source_data=unreal.InterchangeManager.create_source_data(str(source));check(source_data is not None and manager.can_translate_source_data(source_data,scene_import_only=False) is True,'translator unavailable/unknown')
  params=unreal.ImportAssetParameters();params.is_automated=True;params.follow_redirectors=False;params.replace_existing=False;params.force_show_dialog=False;params.destination_name='SM_Fixture';params.override_pipelines=[unreal.SoftObjectPath(ref(m['pipeline']['asset']))]
  if before_objects:params.reimport_asset=before_objects[0];params.reimport_source_index=0
  # All input/API/pipeline/current target preflight completed before local journal
  # and first UE mutator. Exclusive store serializes cooperating callers only.
  with store.Store(directory,context) as session:
   check(session.data==data,'ledger changed since preflight')
   check(filehash(source)==m['sha256'] and filehash(pipeline_file)==m['pipeline']['sha256'],'source/pipeline changed during preflight')
   check(files_in_content(root,expected,expected)==files,'target changed during preflight')
   inventory_closed(unreal,library,manager,m,expected,expected)
   check(unreal.SourceControl.is_enabled() is False,'source control enabled during preflight')
   session.intent(uuid.uuid4().hex,dict(action=out['action'],manifest=m,observed_before=files))
   started=True;out['partial_side_effects_possible']=True;out['execution']='OPT-IN FIXTURE MUTATION; RUNTIME UNVERIFIED'
   try:
    returned=manager.reimport_asset(before_objects[0],params) if before_objects else manager.import_asset(m['scope'],source_data,params)
    check(returned is not None,'import returned None; side effects unknown')
    returned=list(returned);returned_paths=[]
    for obj in returned:returned_paths.append(method(obj,'get_path_name')())
    allowed_refs={ref(m['mesh']),ref(m['material'])}
    check(returned_paths and len(set(returned_paths))==len(returned_paths) and set(returned_paths)<=allowed_refs and ref(m['mesh']) in returned_paths and (before_objects is not None or set(returned_paths)==allowed_refs),'unexpected/incomplete returned objects')
    check(listed(library)=={m['pipeline']['asset'],m['mesh'],m['material']},'unexpected/missing imported inventory')
    metadata,objects=observe(unreal,library,subsystem,m)
    for obj in objects:
     check(unreal.SourceControl.is_enabled() is False,'source control enabled; stop before save/checkout')
     check(library.save_loaded_asset(obj,only_if_is_dirty=False) is True,'save failed after possible import')
    metadata,objects=observe(unreal,library,subsystem,m)  # Save/build may change metadata.
    mesh_report=build_report(unreal,m['scope']+'/StaticMeshes')
    check(mesh_report['complete'] is True and mesh_report['enumerated']==1 and mesh_report['exported']==1,'stage1 mesh export incomplete; no invented coverage')
    after=files_in_content(root,{m['pipeline']['asset'],m['mesh'],m['material']},{m['pipeline']['asset'],m['mesh'],m['material']})
    check(filehash(source)==m['sha256'] and filehash(pipeline_file)==m['pipeline']['sha256'],'source/pipeline changed during mutation')
    rc,audit=provenance.audit(root);check(rc==0,'post-import provenance inventory failed')
    source_binding(manager,objects[0],source)
    inventory_closed(unreal,library,manager,m,{m['pipeline']['asset'],m['mesh'],m['material']},{m['mesh'],m['material']})
    receipt=dict(receipt_id=uuid.uuid4().hex,recorded_at=int(time.time()),status='observed',source=m['source'],source_sha256=m['sha256'],pipeline=copy.deepcopy(m['pipeline']),fingerprint=fp,observation=dict(metadata=metadata,files=after))
    session.complete(receipt);out.update(status='OBSERVED POSTCHECKS; RUNTIME UNVERIFIED',receipt_id=receipt['receipt_id'],observation=receipt['observation'],mesh_metadata_report=mesh_report,partial_side_effects_possible=False);return 0,out
   except BaseException as exc:
    out['recovery']=dict(reason=str(exc),ledger=str(session.path),instruction='retain pending/history and assets; manually inspect fixture; no automatic delete/retry')
    try:session.partial(str(exc),list(library.list_assets('/Game',recursive=True,include_folder=False)))
    except BaseException as journal_exc:out['issues'].append('partial journal failure: '+str(journal_exc))
    raise
 except BaseException as exc:
  code=exc.code if isinstance(exc,common.Problem) else 3
  out['issues'].append(str(exc));out['status']='PARTIAL / NOT ASSESSED' if started else ('FAIL' if code==1 else 'NOT ASSESSED')
  if started:out['partial_side_effects_possible']=True
  if started and not out['recovery']:out['recovery']=dict(reason=str(exc),instruction='inspect fixture and pending ledger manually')
  return code,out
