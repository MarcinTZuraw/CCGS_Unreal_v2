#!/usr/bin/env python3
"""Bounded declaration/receipt planner. NEVER launches UE or imports an asset."""
import argparse,hashlib,json,math,re,sys,time
from pathlib import Path
import asset_provenance as provenance

TOKEN=r'[A-Za-z0-9_]+'
META={'kind','skeleton','weights','lods','nanite','material_slots','rig','abp','animations'}
class Problem(ValueError):
 def __init__(self,code,message):super().__init__(message);self.code=code

def require(ok,message,code=3):
 if not ok:raise Problem(code,message)
def integer(v):return type(v) is int and v>=0
def token(v):return type(v) is str and re.fullmatch(TOKEN,v) is not None
def hexdigest(v):return type(v) is str and re.fullmatch('[0-9a-f]{64}',v) is not None
def scope(v):return type(v) is str and re.fullmatch('/Game/CCGSTest/'+TOKEN+'(?:/'+TOKEN+')*',v) is not None
def package(v):return type(v) is str and re.fullmatch('/Game/CCGSTest(?:/'+TOKEN+')+',v) is not None
def object_ref(v):
 if type(v) is not str or v.count('.')!=1:return False
 p,n=v.split('.');return package(p) and token(n) and p.rsplit('/',1)[1]==n

def fields(value,keys,label):require(type(value) is dict and set(value)==set(keys),label+': unknown/missing fields')
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def loads(text):
 def pairs(items):
  out={}
  for k,v in items:
   if k in out:raise ValueError('duplicate JSON key: '+k)
   out[k]=v
  return out
 def bad(v):raise ValueError('nonfinite JSON: '+v)
 return json.loads(text,object_pairs_hook=pairs,parse_constant=bad)

def local(root,rel):
 try:
  path=provenance.local(root,rel)
  parent=root
  for part in rel.split('/'):
   names=[p.name for p in parent.iterdir()]
   if part not in names:
    require(not any(provenance.folded(part)==provenance.folded(n) for n in names),'path case/normalization mismatch: '+rel,1)
    raise FileNotFoundError(rel)
   parent=parent/part
  return path
 except provenance.PolicyError as exc:raise Problem(1,str(exc)) from exc

def metadata(value,kind):
 fields(value,META,'metadata')
 require(value['kind']==kind,'static/skeletal class mismatch',1)
 require(type(value['lods']) is int and value['lods']>0,'unknown/invalid LOD count')
 require(value['nanite'] in ('on','off'),'unknown Nanite declaration')
 slots=value['material_slots']
 require(type(slots) is list and slots and all(token(s) for s in slots),'unknown/empty material slot names')
 require(len({s.casefold() for s in slots})==len(slots),'duplicate/case-ambiguous slots',1)
 require(type(value['animations']) is list and all(object_ref(x) for x in value['animations']),'unknown animation references')
 if kind=='static':
  require(all(value[k] is None for k in ('skeleton','weights','rig','abp')) and not value['animations'],'static mesh cannot pretend to be a rig/animation',1)
 else:
  require(object_ref(value['skeleton']),'missing skeleton; rig generation not supported')
  require(value['weights']=='present','missing/unknown skin weights; no generated fallback')
  require(value['rig']=='present','missing rig; no generated fallback')
  require(object_ref(value['abp']),'missing ABP; no generated fallback')
  require(bool(value['animations']),'missing animations; no generated fallback')
  require(value['nanite']=='off','skeletal Nanite-on preservation uncalibrated by this adapter (not an UE support claim)')

def context(root,project,allow_project,target_root):
 require(type(root) in (str,Path) or isinstance(root,Path),'root required',2)
 require(str(root).strip()!='','blank root',2)
 require(isinstance(project,(str,Path)) and str(project).strip() and isinstance(allow_project,(str,Path)) and str(allow_project).strip(),'explicit project and allow-project required',2)
 root=Path(root).resolve();project=Path(project);allowed=Path(allow_project)
 require(project.is_absolute() and allowed.is_absolute(),'exact absolute project opt-in required',2)
 require(scope(target_root),'explicit fixture target root required',2)
 require(root.is_dir(),'root unavailable',2)
 require(project.suffix=='.uproject' and project.resolve()==allowed.resolve() and project.is_file(),'allow-project must select exact existing uproject',2)
 require(project.resolve().parent==root,'project must be directly in selected root',2)
 require(not project.is_symlink() and not allowed.is_symlink(),'project link not allowed',2)
 return root,project.resolve()

def validate_manifest(manifest,*,root,project,allow_project,target_root):
 root,project=context(root,project,allow_project,target_root)
 fields(manifest,{'schema','version','project','scope','pipeline','items'},'manifest')
 require(manifest['schema']=='ccgs.interchange-manifest' and type(manifest['version']) is int and manifest['version']==1,'unsupported manifest version')
 require(manifest['scope']==target_root,'manifest target root differs from opt-in',2)
 require(local(root,manifest['project'])==project,'manifest project differs from exact opt-in',2)
 fields(manifest['pipeline'],{'asset','config'},'pipeline')
 require(package(manifest['pipeline']['asset']) and type(manifest['pipeline']['config']) is dict,'unknown pipeline declaration')
 digest(manifest['pipeline'])  # Reject nonfinite/unsupported in-memory inputs too.
 require(type(manifest['items']) is list and manifest['items'],'zero items: no import coverage')
 ids=set();dests=set();sources=set()
 for item in manifest['items']:
  fields(item,{'id','source','sha256','dest','kind','source_metadata','expected'},'item')
  require(token(item['id']),'noncanonical item ID',1)
  require(package(item['dest']) and item['dest'].startswith(target_root+'/'),'destination outside exact target root',1)
  require(item['kind'] in ('static','skeletal'),'unknown/unsupported class: no fallback')
  for seen,key in ((ids,item['id']),(dests,item['dest']),(sources,item['source'])):
   require(type(key) is str and provenance.folded(key) not in seen,'duplicate/case-ambiguous ID/source/target',1);seen.add(provenance.folded(key))
  require(item['source'].startswith('SourceArt/'),'source must be in SourceArt component boundary',1)
  source=local(root,item['source']);require(source.is_file(),'source missing/not regular')
  require(source.suffix.lower() in ('.fbx','.gltf','.glb'),'source format outside this planner profile')
  require(hexdigest(item['sha256']),'invalid source hash declaration',1)
  require(hashlib.sha256(source.read_bytes()).hexdigest()==item['sha256'],'source hash mismatch',1)
  metadata(item['source_metadata'],item['kind']);metadata(item['expected'],item['kind'])
  require(item['source_metadata']==item['expected'],'declared preservation mismatch (slots/order/type/LOD/rig data)',1)
 rc,audit=provenance.audit(root)
 require(rc==0,'provenance preflight: '+audit.get('reason','unavailable'),1 if rc==1 else 3)
 return root,project,audit

def assess(manifest,ledger,observation,*,root,project,allow_project,target_root,max_age,now,allow_reimport=()):
 out=dict(schema='ccgs.interchange-plan',version=1,status='NOT ASSESSED',execution='DRY RUN / NOT EXECUTED',items=[],issues=[],runtime_verified=False,asset_quality_assessed=False,commercial_release_authorized=False,legal_verdict='NOT ASSESSED',assessment_scope='source hashes, declared metadata and supplied receipt/observation consistency only')
 try:
  root,project,audit=validate_manifest(manifest,root=root,project=project,allow_project=allow_project,target_root=target_root)
  out.update(project=str(project),scope=target_root,provenance_audit=audit)
  require(integer(max_age) and integer(now),'explicit nonnegative integer max_age/now required',2)
  require(type(allow_reimport) in (list,tuple) and all(token(x) and x in {i['id'] for i in manifest['items']} for x in allow_reimport),'reimport allowlist must contain exact manifest IDs, not wildcard/case aliases',2)
  fields(ledger,{'schema','version','project','scope','history'},'ledger')
  fields(observation,{'schema','version','project','scope','captured_at','complete','assets'},'observation')
  for obj,name in ((ledger,'ledger'),(observation,'observation')):
   require(obj['schema']=='ccgs.interchange-'+name and type(obj['version']) is int and obj['version']==1,'unknown '+name+' schema')
   require(obj['project']==str(project) and obj['scope']==target_root,'stale/foreign '+name+' context')
  require(observation['complete'] is True and integer(observation['captured_at']) and 0<=now-observation['captured_at']<=max_age,'incomplete/future/stale observation')
  require(type(ledger['history']) is list and type(observation['assets']) is list,'history/assets must be lists')
  latest={};receipts=set();time_before=-1;id_case={}
  for r in ledger['history']:
   fields(r,{'id','dest','fingerprint','metadata_digest','receipt_id','status','recorded_at'},'receipt')
   require(token(r['id']) and token(r['receipt_id']) and package(r['dest']) and r['dest'].startswith(target_root+'/'),'invalid receipt identity')
   require(hexdigest(r['fingerprint']) and hexdigest(r['metadata_digest']) and r['status'] in ('verified','partial'),'invalid receipt state')
   require(integer(r['recorded_at']) and time_before<=r['recorded_at']<=now,'invalid history chronology');time_before=r['recorded_at']
   require(r['receipt_id'] not in receipts,'duplicate receipt ID');receipts.add(r['receipt_id'])
   key=r['id'].casefold();require(key not in id_case or id_case[key]==r['id'],'case ambiguous history ID');id_case[key]=r['id']
   if r['id'] in latest:require(latest[r['id']]['dest']==r['dest'],'receipt ID moved target: manual conflict resolution required')
   latest[r['id']]=r
  require(len({r['dest'].casefold() for r in latest.values()})==len(latest),'multiple owners for same destination')
  observed={};obsids=set()
  for asset in observation['assets']:
   fields(asset,{'id','dest','receipt_id','metadata'},'observed asset')
   require(token(asset['id']) and token(asset['receipt_id']) and package(asset['dest']) and asset['dest'].startswith(target_root+'/'),'invalid observed identity')
   require(asset['dest'].casefold() not in observed and asset['id'].casefold() not in obsids,'duplicate/case ambiguous observed asset')
   require(type(asset['metadata']) is dict and asset['metadata'].get('kind') in ('static','skeletal'),'unknown observed class')
   metadata(asset['metadata'],asset['metadata']['kind'])
   observed[asset['dest'].casefold()]=asset;obsids.add(asset['id'].casefold())
  # Global bidirectional identity binding across all three schemas, not just
  # occupancy of the newly proposed target. No adoption/move/case-alias fallback.
  owner_bindings={};target_bindings={}
  for record in list(latest.values())+observation['assets']+manifest['items']:
   owner,destination=record['id'],record['dest'];pair=(owner,destination)
   require(owner_bindings.get(owner.casefold(),pair)==pair,'CONFLICT: owner ID already bound to a different target/case')
   require(target_bindings.get(destination.casefold(),pair)==pair,'CONFLICT: target already bound to a different owner/case')
   owner_bindings[owner.casefold()]=pair;target_bindings[destination.casefold()]=pair
  # History reserves ownership even if its item disappeared from this manifest.
  # Missing/partial/foreign orphan state is not permission to import over it.
  for r in latest.values():
   a=observed.get(r['dest'].casefold())
   require(a is not None and a['dest']==r['dest'] and a['id']==r['id'] and a['receipt_id']==r['receipt_id'] and r['status']=='verified','CONFLICT: expected ledger asset missing/foreign/partial (including orphan)')
   require(digest(a['metadata'])==r['metadata_digest'],'CONFLICT: stale ledger observation metadata')
  for item in manifest['items']:
   fp=digest(dict(project=str(project),scope=target_root,pipeline=manifest['pipeline'],item=item))
   r=latest.get(item['id']);a=observed.get(item['dest'].casefold())
   if r is None:
    require(a is None and item['id'].casefold() not in id_case,'CONFLICT: target occupied or case-alias owner; no overwrite')
    action='IMPORT'
   else:
    require(r['dest']==item['dest'] and a is not None,'CONFLICT: expected ledger asset missing/moved')
    require(a['dest']==item['dest'] and a['id']==item['id'] and a['receipt_id']==r['receipt_id'] and r['status']=='verified','CONFLICT: foreign target or partial/stale receipt')
    require(digest(a['metadata'])==r['metadata_digest'],'CONFLICT: observed target metadata no longer matches receipt')
    action='NOOP' if fp==r['fingerprint'] else 'REIMPORT'
    if action=='NOOP':require(a['metadata']==item['expected'],'CONFLICT: receipt is not evidence of expected metadata')
   out['items'].append(dict(id=item['id'],dest=item['dest'],action=action,fingerprint=fp,requires_reimport_optin=action=='REIMPORT',optin_present=action=='REIMPORT' and item['id'] in allow_reimport))
  out['orphan_receipt_ids']=[r['receipt_id'] for key,r in latest.items() if key not in {i['id'] for i in manifest['items']}]
  out['status']='PREPARED';return 0,out
 except Problem as exc:
  rc=exc.code;out['issues'].append(str(exc));out['status']='FAIL' if rc==1 else 'NOT ASSESSED'
 except (OSError,ValueError,TypeError,KeyError,RuntimeError) as exc:
  rc=3;out['issues'].append(str(exc))
 return rc,out

def diff_listings(before,after):
 out=dict(schema='ccgs.import-listing-diff',version=1,status='NOT ASSESSED',added=[],removed=[],changed=[],runtime_verified=False)
 try:
  maps=[]
  for listing in (before,after):
   fields(listing,{'schema','version','files'},'listing')
   require(listing['schema']=='ccgs.asset-file-listing' and type(listing['version']) is int and listing['version']==1 and type(listing['files']) is list,'invalid listing')
   found={};aliases=set()
   for item in listing['files']:
    fields(item,{'path','size','sha256'},'listing file');provenance.relative(item['path'])
    require(item['path'].startswith('Content/') and integer(item['size']) and hexdigest(item['sha256']),'invalid listing file')
    require(item['path'].casefold() not in aliases,'listing case collision');aliases.add(item['path'].casefold());found[item['path']]=item
   require(found,'zero listing coverage');maps.append(found)
  a,b=maps;out.update(added=sorted(b.keys()-a.keys()),removed=sorted(a.keys()-b.keys()),changed=sorted(k for k in a.keys()&b.keys() if a[k]!=b[k]))
  rc=1 if out['added'] or out['removed'] or out['changed'] else 0
  out['status']='DIFFERENT' if rc else 'IDENTICAL SUPPLIED LISTINGS';return rc,out
 except (ValueError,TypeError,KeyError):return 3,out

def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('command',choices=['validate','plan','diff'])
 for name in ('root','project','allow-project','target-root','manifest','state','observation','before','after'):p.add_argument('--'+name)
 p.add_argument('--max-age',type=int);p.add_argument('--allow-reimport',action='append',default=[])
 try:a=p.parse_args(argv)
 except SystemExit as exc:return int(exc.code)
 try:
  require(type(a.root) is str and bool(a.root.strip()),'explicit nonblank --root required',2);root=Path(a.root).resolve()
  def read(name):require(type(name) is str,'explicit input filename required',2);return loads(local(root,name).read_text(encoding='utf-8-sig'))
  if a.command=='diff':rc,out=diff_listings(read(a.before),read(a.after))
  elif a.command=='validate':
   m=read(a.manifest);validate_manifest(m,root=root,project=a.project,allow_project=a.allow_project,target_root=a.target_root)
   rc,out=0,dict(schema='ccgs.interchange-validation',version=1,status='DECLARATIONS PREPARED',execution='NOT EXECUTED',asset_quality_assessed=False,commercial_release_authorized=False)
  else:rc,out=assess(read(a.manifest),read(a.state),read(a.observation),root=root,project=a.project,allow_project=a.allow_project,target_root=a.target_root,max_age=a.max_age,now=int(time.time()),allow_reimport=a.allow_reimport)
 except Problem as exc:rc,out=exc.code,dict(status='FAIL' if exc.code==1 else 'NOT ASSESSED',issues=[str(exc)])
 except (OSError,ValueError,TypeError,RuntimeError) as exc:rc,out=3,dict(status='NOT ASSESSED',issues=[str(exc)])
 out.setdefault('schema','ccgs.interchange-'+{'validate':'validation','plan':'plan','diff':'listing-diff'}[a.command]);out.setdefault('version',1)
 out.setdefault('execution','DRY RUN / NOT EXECUTED');out.setdefault('runtime_verified',False)
 print(json.dumps(out,sort_keys=True,allow_nan=False));return rc
if __name__=='__main__':sys.exit(main())
