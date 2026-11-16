"""Deliberately narrow glTF2 static source profile; not a general glTF validator.

Khronos glTF2 buffer/accessor/mesh rules; unknown fields/semantics reject.
Eight MiB is an input resource cap, NOT an asset-quality/AAA threshold.
"""
import base64,binascii,math,struct
import ue_import_manifest as common
MAX_BYTES=8*1024*1024

def check(ok,why):
 if not ok:raise ValueError(why)
def keys(obj,required,optional=()):check(type(obj) is dict and set(required)<=set(obj)<=set(required)|set(optional),'unknown/missing glTF fields')
def count(v):return type(v) is int and v>0
def zero(v):return type(v) is int and v==0
def one(seq):check(type(seq) is list and len(seq)==1,'single object required');return seq[0]
def numbers(v,n):return type(v) is list and len(v)==n and all(type(x) in (int,float) and math.isfinite(x) for x in v)

def inspect_bytes(data):
 try:
  check(type(data) is bytes and 0<len(data)<=MAX_BYTES,'source byte cap/empty input')
  doc=common.loads(data.decode('utf-8'))
  keys(doc,{'asset','scene','scenes','nodes','meshes','materials','buffers','bufferViews','accessors'})
  keys(doc['asset'],{'version'}, {'generator','copyright'});check(doc['asset']['version']=='2.0','glTF2 only')
  for key in ('generator','copyright'):
   if key in doc['asset']:check(type(doc['asset'][key]) is str,'asset annotation type')
  check(zero(doc['scene']),'one selected scene');scene=one(doc['scenes']);keys(scene,{'nodes'});check(type(scene['nodes']) is list and len(scene['nodes'])==1 and zero(scene['nodes'][0]),'identity scene')
  node=one(doc['nodes']);keys(node,{'mesh'});check(zero(node['mesh']),'identity static node only')
  mesh=one(doc['meshes']);keys(mesh,{'name','primitives'});check(common.token(mesh['name']),'mesh name')
  primitive=one(mesh['primitives']);keys(primitive,{'attributes','indices','material'}, {'mode'})
  check(type(primitive.get('mode',4)) is int and primitive.get('mode',4)==4,'triangles only')
  keys(primitive['attributes'],{'POSITION'});check(zero(primitive['attributes']['POSITION']) and type(primitive['indices']) is int and primitive['indices']==1 and zero(primitive['material']),'canonical source references')
  material=one(doc['materials']);keys(material,{'name'});check(common.token(material['name']),'named material only (no textures/PBR extras in this profile)')
  buf=one(doc['buffers']);keys(buf,{'uri','byteLength'});check(count(buf['byteLength']) and buf['byteLength']<=MAX_BYTES,'buffer size')
  prefix=next((p for p in ('data:application/octet-stream;base64,','data:application/gltf-buffer;base64,') if type(buf['uri']) is str and buf['uri'].startswith(p)),None)
  check(prefix is not None,'external/unknown resource forbidden');raw=base64.b64decode(buf['uri'][len(prefix):],validate=True);check(len(raw)==buf['byteLength'],'buffer length mismatch')
  views=doc['bufferViews'];access=doc['accessors'];check(type(views) is list and len(views)==2 and type(access) is list and len(access)==2,'two explicit accessors/views')
  arrays=[]
  for i,(view,a,fmt,shape,target) in enumerate(zip(views,access,('3f','H'),('VEC3','SCALAR'),(34962,34963))):
   keys(view,{'buffer','byteLength'},{'byteOffset','target'});keys(a,{'bufferView','componentType','count','type'}, {'byteOffset','normalized','min','max'})
   check(zero(view['buffer']) and type(a['bufferView']) is int and a['bufferView']==i,'buffer identity')
   check(type(a['componentType']) is int and a['componentType']==(5126 if i==0 else 5123) and a['type']==shape,'accessor type')
   check('normalized' not in a or a['normalized'] is False,'no normalized accessor')
   check(count(a['count']) and a['count']<=65535,'bounded exact count');check(count(view['byteLength']),'view length')
   if 'target' in view:check(type(view['target']) is int and view['target']==target,'view target')
   start=view.get('byteOffset',0);offset=a.get('byteOffset',0);size=struct.calcsize('<'+fmt);align=4 if i==0 else 2
   check(type(start) is int and start>=0 and start%align==0 and type(offset) is int and offset>=0 and offset%align==0,'offset alignment')
   check(start+view['byteLength']<=len(raw) and offset+a['count']*size<=view['byteLength'],'accessor/view out of bounds')
   values=list(struct.iter_unpack('<'+fmt,raw[start+offset:start+offset+a['count']*size]));arrays.append(values)
   check(all(math.isfinite(x) for v in values for x in v),'nonfinite binary values')
   for name,fn in (('min',min),('max',max)):
    if i==0 or name in a:
     check(name in a and numbers(a[name],len(values[0])),'missing/invalid accessor bounds')
     actual=[fn(v[k] for v in values) for k in range(len(values[0]))]
     expected=[struct.unpack('<f',struct.pack('<f',x))[0] for x in a[name]] if i==0 else a[name]
     check(actual==expected,'accessor bounds mismatch')
  positions,indices=arrays;indices=[x[0] for x in indices]
  check(len(positions)>=3 and len(indices)%3==0,'triangle counts')
  check(all(0<=x<min(len(positions),65535) for x in indices),'index out of range/restart')
  for i in range(0,len(indices),3):
   a,b,c=[positions[k] for k in indices[i:i+3]];u=[b[k]-a[k] for k in range(3)];v=[c[k]-a[k] for k in range(3)]
   cross=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];check(any(x!=0 for x in cross),'degenerate triangle')
  return dict(profile='embedded-static-gltf-v1',kind='static',mesh=mesh['name'],slot=material['name'],vertex_count=len(positions),index_count=len(indices),lods=1,nanite=False,skeleton=None,weights=None,animations=[])
 except (KeyError,TypeError,UnicodeError,struct.error,binascii.Error,OverflowError,RecursionError) as exc:raise ValueError('invalid/unsupported source: '+str(exc)) from exc
