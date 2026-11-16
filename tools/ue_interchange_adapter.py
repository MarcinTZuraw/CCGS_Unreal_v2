#!/usr/bin/env python3
"""Documented read-only Interchange preflight. Mutating import is BLOCKED.

No shipped executor can yet verify source skin/LOD/slot graph and output closure.
Fake callback recovery contracts below are NOT an enabled UE import route.
"""
from pathlib import Path
import ue_import_manifest as planner

BLOCKERS=[
 'No calibrated pretranslation reader for actual source class/skeleton/per-vertex weights/LOD/named slots; manifest sidecars are assertions only.',
 'No verified output/dependency closure: documented import_asset may create MANY assets, not only destination_name.',
 'No verified 5.7.4 preservation/post-import receipt and crash-durable journal implementation; no mutation enabled.'
]
def method(obj,name):
 value=getattr(obj,name,None)
 planner.require(callable(value),'missing/unsupported API: '+name)
 return value

def preflight(manifest,ledger,observation,*,unreal=None,dry_run=True,**context):
 rc,out=planner.assess(manifest,ledger,observation,**context)
 if rc or dry_run:return rc,out  # No import of unreal and ZERO Unreal calls.
 out.update(status='NOT ASSESSED',execution='READ-ONLY PROBE; IMPORT BLOCKED',blockers=list(BLOCKERS))
 try:
  if unreal is None:
   import unreal
  # Check all required class-level surfaces before even calling read-only probes.
  paths=getattr(unreal,'Paths',None);manager_class=getattr(unreal,'InterchangeManager',None);library=getattr(unreal,'EditorAssetLibrary',None)
  active_project=method(paths,'get_project_file_path')
  get_manager=method(manager_class,'get_interchange_manager_scripted')
  create_source=method(manager_class,'create_source_data')
  list_assets=method(library,'list_assets')
  method(unreal,'ImportAssetParameters')  # Presence only; no constructor/settings mutation.
  active=Path(active_project())
  planner.require(active.is_absolute() and active.resolve()==Path(out['project']),'active editor project differs from exact opt-in')
  manager=get_manager()
  can_translate=method(manager,'can_translate_source_data')
  method(manager,'import_asset');method(manager,'reimport_asset')  # Never called.
  for item in manifest['items']:
   source=create_source(str(planner.local(Path(out['project']).parent,item['source'])))
   planner.require(source is not None and can_translate(source,scene_import_only=False) is True,'translator unavailable/unknown; no source parsing attestation')
  actual=list(list_assets(out['scope'],recursive=True,include_folder=False))
  seen=set()
  for path in actual:
   planner.require(type(path) is str,'unknown asset path from registry')
   base,sep,obj=path.partition('.')
   planner.require(planner.package(base) and base.startswith(out['scope']+'/') and (not sep or obj==base.rsplit('/',1)[1]),'out-of-scope/ambiguous registry result')
   planner.require(base.casefold() not in seen,'case/duplicate registry result');seen.add(base.casefold())
  expected={a['dest'].casefold() for a in observation['assets']}
  planner.require(seen==expected,'CONFLICT: actual target listing differs from supplied observation (metadata still unverified)')
  out['probed_asset_paths']=actual
 except Exception as exc:
  out['issues'].append('read-only API probe blocked: '+str(exc))
 return 3,out

def capture_attempt(attempt_id,targets,operation,receipt_check,emit):
 """Callback/journal CONTRACT ONLY; not connected to UE or ledger promotion.

 emit(event) must acknowledge persistence with literal True before operation.
 This code cannot prove that callback durability is honest; no crash certification.
 """
 out=dict(schema='ccgs.import-attempt-result',version=1,status='NOT ASSESSED',runtime_verified=False,partial_side_effects_possible=False,auto_deleted=False,recovery={},issues=[])
 def event(kind,**extra):return dict(schema='ccgs.import-attempt-event',version=1,event=kind,attempt_id=attempt_id,targets=targets,**extra)
 try:
  planner.require(planner.token(attempt_id) and type(targets) is list and targets and all(planner.package(p) for p in targets),'invalid attempt identity')
  planner.require(all(callable(f) for f in (operation,receipt_check,emit)),'missing contract callbacks')
  planner.require(emit(event('intent')) is True,'intent journal not acknowledged; operation NOT started')
  out['partial_side_effects_possible']=True  # Set BEFORE potentially mutating call.
  result=operation()
  planner.require(receipt_check(result) is True,'receipt verification failed after possible side effects')
  planner.require(emit(event('contract_complete')) is True,'completion journal not acknowledged')
  out['status']='CALLBACK CONTRACT COMPLETE';return 0,out
 except Exception as exc:
  out['issues'].append(str(exc))
  if out['partial_side_effects_possible']:
   out['recovery']=dict(attempt_id=attempt_id,targets=targets,reason=str(exc),instruction='retain journal; inspect affected assets manually; no automatic delete/retry/success receipt')
   try:planner.require(emit(event('partial',recovery=out['recovery'])) is True,'partial journal not acknowledged')
   except Exception as journal_exc:out['issues'].append('recovery journal failure: '+str(journal_exc))
 return 3,out
