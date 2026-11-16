"""Real local journal/CAS/lock contracts, no Unreal process."""
import hashlib,importlib.util,json,os,subprocess,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
class StoreTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(dir=Path(__file__).parent.parent/'test-temp');self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name);self.context={'fixture_id':'Own','project':'/fixture.uproject','scope':'/Game/CCGSTest/Own'}
 def module(self):
  p=Path(__file__).with_name('fixture_store.py');self.assertTrue(p.exists(),'store absent');spec=importlib.util.spec_from_file_location('fixture_store_tested',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
 def init(self):
  m=self.module();(self.root/'ledger.json').write_text(json.dumps(dict(schema='ccgs.fixture-ledger',version=1,context=self.context,pending=None,history=[])));return m
 def test_intent_is_durable_before_action_and_append_history(self):
  m=self.init()
  with m.Store(self.root,self.context) as s:
   s.intent('attempt1',{'source':'SourceArt/a.gltf'});self.assertEqual(m.read(self.root/'ledger.json')['pending']['attempt'],'attempt1')
   s.complete({'receipt':'one'});self.assertEqual(s.data['history'],[{'receipt':'one'}]);self.assertIsNone(s.data['pending'])
  self.assertFalse((self.root/'.lock').exists())
 def test_pending_partial_not_cleared_or_automatically_retried(self):
  m=self.init()
  with m.Store(self.root,self.context) as s:s.intent('attempt1',{});s.partial('SYNTHETIC after write',['/Game/CCGSTest/Own/SM_A'])
  data=m.read(self.root/'ledger.json');self.assertTrue(data['pending']);self.assertEqual(data['history'],[])
  with self.assertRaises(ValueError):
   with m.Store(self.root,self.context):pass
 def test_corrupt_missing_unknown_ledger_rejected(self):
  m=self.module()
  for text in ('','{}','{','{"version":1,"version":1}'):
   (self.root/'ledger.json').write_text(text)
   with self.assertRaises(ValueError):
    with m.Store(self.root,self.context):pass
  (self.root/'ledger.json').unlink()
  with self.assertRaises((ValueError,OSError)):
   with m.Store(self.root,self.context):pass
 def test_second_process_lock_and_no_stale_lock_breaking(self):
  m=self.init()
  with m.Store(self.root,self.context):
   code='import sys,json;from pathlib import Path;from fixture_store import Store\ntry:\n with Store(Path(sys.argv[1]),json.loads(sys.argv[2])):pass\nexcept FileExistsError:sys.exit(0)\nsys.exit(8)'
   r=subprocess.run([sys.executable,'-c',code,str(self.root),json.dumps(self.context)],cwd=Path(__file__).parent,capture_output=True,text=True);self.assertEqual(r.returncode,0,r.stderr)
  (self.root/'.lock').write_text('stale')
  with self.assertRaises(FileExistsError):
   with m.Store(self.root,self.context):pass
  self.assertEqual((self.root/'.lock').read_text(),'stale')
 def test_real_child_process_exit_preserves_intent_and_lock(self):
  m=self.init()
  code='import sys,json,os;from pathlib import Path;from fixture_store import Store\nwith Store(Path(sys.argv[1]),json.loads(sys.argv[2])) as store:\n store.intent("crashed_attempt",{})\n os._exit(19)'
  r=subprocess.run([sys.executable,'-c',code,str(self.root),json.dumps(self.context)],cwd=Path(__file__).parent,capture_output=True,text=True)
  self.assertEqual(r.returncode,19,r.stderr);self.assertTrue((self.root/'.lock').exists());self.assertEqual(m.read(self.root/'ledger.json')['pending']['attempt'],'crashed_attempt')
  with self.assertRaises(ValueError):
   with m.Store(self.root,self.context):pass
 def test_cas_detects_external_change(self):
  m=self.init()
  with m.Store(self.root,self.context) as s:
   (self.root/'ledger.json').write_text('{}')
   with self.assertRaises(ValueError):s.intent('attempt1',{})
  self.assertEqual((self.root/'ledger.json').read_text(),'{}')
 def test_replace_failure_preserves_original_and_cleans_own_temp(self):
  m=self.init();original=(self.root/'ledger.json').read_bytes()
  with patch.object(m.os,'replace',side_effect=OSError('SYNTHETIC replace failure')):
   with self.assertRaises(OSError):m.atomic(self.root/'ledger.json',{'x':1})
  self.assertEqual((self.root/'ledger.json').read_bytes(),original);self.assertEqual(sorted(p.name for p in self.root.iterdir()),['ledger.json'])
 def test_asset_hash_streams_instead_of_whole_file_read(self):
  m=self.init();p=self.root/'asset.uasset';p.write_bytes(b'SYNTHETIC');expected=hashlib.sha256(b'SYNTHETIC').hexdigest()
  with patch.object(Path,'read_bytes',side_effect=AssertionError('whole-file read forbidden')):
   try:actual=m.sha(p)
   except AssertionError:self.fail('asset hashes must use bounded streaming reads')
  self.assertEqual(actual,expected)
 def test_store_symlink_or_hardlink_rejected(self):
  m=self.init();path=self.root/'ledger.json';path.rename(self.root/'real.json');path.symlink_to(self.root/'real.json')
  with self.assertRaises(ValueError):m.read(path)
  path.unlink();os.link(self.root/'real.json',path)
  with self.assertRaises(ValueError):m.read(path)
if __name__=='__main__':unittest.main(verbosity=2)
