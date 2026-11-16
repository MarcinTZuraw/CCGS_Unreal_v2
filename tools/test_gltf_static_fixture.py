"""Synthetic self-authored triangle contract; NOT UE translator verification."""
import base64,copy,importlib.util,json,struct,unittest
from pathlib import Path

def triangle():
 raw=struct.pack('<9f3H',0,0,0,1,0,0,0,1,0,0,1,2)
 return dict(asset={'version':'2.0'},scene=0,scenes=[{'nodes':[0]}],nodes=[{'mesh':0}],meshes=[{'name':'SM_Fixture','primitives':[{'attributes':{'POSITION':0},'indices':1,'material':0,'mode':4}]}],materials=[{'name':'FixtureMaterial'}],buffers=[{'uri':'data:application/octet-stream;base64,'+base64.b64encode(raw).decode(),'byteLength':len(raw)}],bufferViews=[{'buffer':0,'byteOffset':0,'byteLength':36},{'buffer':0,'byteOffset':36,'byteLength':6}],accessors=[{'bufferView':0,'componentType':5126,'count':3,'type':'VEC3','min':[0,0,0],'max':[1,1,0]},{'bufferView':1,'componentType':5123,'count':3,'type':'SCALAR'}])

class GltfTests(unittest.TestCase):
 def module(self):
  p=Path(__file__).with_name('gltf_static_fixture.py');self.assertTrue(p.exists(),'source reader absent')
  spec=importlib.util.spec_from_file_location('reader_tested',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
 def inspect(self,value):return self.module().inspect_bytes(json.dumps(value).encode())
 def rejected(self,value):
  with self.assertRaises(ValueError):self.inspect(value)
 def test_positive_real_binary_buffers(self):
  r=self.inspect(triangle());self.assertEqual((r['vertex_count'],r['index_count'],r['slot']),(3,3,'FixtureMaterial'));self.assertEqual(r['kind'],'static');self.assertFalse(r['nanite'])
 def test_external_dependencies_and_unsupported_top_level(self):
  for key in ('skins','animations','extensions','extensionsUsed','images','textures','cameras','extras'):
   v=triangle();v[key]=[];self.rejected(v)
  for uri in ('../buffer.bin','file:///x','https://host/a',' data:application/octet-stream;base64,AA=='):
   v=triangle();v['buffers'][0]['uri']=uri;self.rejected(v)
 def test_rig_weights_morphs_unknown_attributes(self):
  for key in ('JOINTS_0','WEIGHTS_0','NORMAL','_CUSTOM'):
   v=triangle();v['meshes'][0]['primitives'][0]['attributes'][key]=0;self.rejected(v)
  for obj,key in [('meshes','weights'),('nodes','skin'),('nodes','matrix')]:
   v=triangle();v[obj][0][key]=[];self.rejected(v)
  v=triangle();v['meshes'][0]['primitives'][0]['targets']=[];self.rejected(v)
 def test_scene_shape_mesh_material_and_topology(self):
  for obj in ('nodes','meshes','materials','scenes'):
   v=triangle();v[obj].append(copy.deepcopy(v[obj][0]));self.rejected(v)
  v=triangle();v['scene']=True;self.rejected(v)
  v=triangle();v['meshes'][0]['primitives'][0]['mode']=5;self.rejected(v)
  v=triangle();v['materials'][0]['name']=' ../bad';self.rejected(v)
 def test_counts_offsets_stride_alignment_and_sparse(self):
  for value in (True,3.0,-1,0,'3',1000000000):
   v=triangle();v['accessors'][0]['count']=value;self.rejected(v)
  for value in (-1,1,1000000):
   v=triangle();v['bufferViews'][0]['byteOffset']=value;self.rejected(v)
  for key,val in [('sparse',{}),('normalized',True),('byteStride',12)]:
   v=triangle();v['accessors'][0][key]=val;self.rejected(v)
 def test_corrupt_base64_buffer_length_and_nonfinite_binary(self):
  for data in ('???','AA=='):
   v=triangle();v['buffers'][0]['uri']='data:application/octet-stream;base64,'+data;self.rejected(v)
  v=triangle();v['buffers'][0]['byteLength']=100;self.rejected(v)
  v=triangle();raw=bytearray(base64.b64decode(v['buffers'][0]['uri'].split(',')[1]));raw[:4]=struct.pack('<f',float('nan'));v['buffers'][0]['uri']='data:application/octet-stream;base64,'+base64.b64encode(raw).decode();self.rejected(v)
 def test_bounds_mismatch_indices_outside_and_degenerate(self):
  v=triangle();v['accessors'][0]['max']=[9,9,9];self.rejected(v)
  for last in (0,3,65535):
   v=triangle();raw=bytearray(base64.b64decode(v['buffers'][0]['uri'].split(',')[1]));raw[-2:]=struct.pack('<H',last);v['buffers'][0]['uri']='data:application/octet-stream;base64,'+base64.b64encode(raw).decode();self.rejected(v)
 def test_duplicate_keys_nonfinite_json_and_size_cap(self):
  m=self.module()
  for raw in (b'{"asset":0,"asset":1}',b'{"a":NaN}',b'{"a":Infinity}',b'{'*100,b' '* (m.MAX_BYTES+1)):
   with self.assertRaises(ValueError):m.inspect_bytes(raw)
if __name__=='__main__':unittest.main(verbosity=2)
