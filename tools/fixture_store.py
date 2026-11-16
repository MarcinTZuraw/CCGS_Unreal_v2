"""Local cooperative single-writer journal/ledger, not a UE transaction.

Atomic same-directory replace + file fsync; POSIX directory fsync. Windows crash
and filesystem durability unverified. No stale lock breaking or asset deletion.
"""
import copy,hashlib,json,os,stat,uuid
from pathlib import Path
from ue_import_manifest import loads

def safe(path):
 path=Path(path)
 if path.parent.is_symlink() or not path.parent.is_dir():raise ValueError('store directory unavailable/link')
 s=path.lstat()
 if not stat.S_ISREG(s.st_mode) or s.st_nlink!=1:raise ValueError('store must be a single regular non-link file')
 return path

def read(path):
 try:return loads(safe(path).read_text(encoding='utf-8'))
 except (OSError,UnicodeError,TypeError,RecursionError) as exc:raise ValueError('ledger unavailable/corrupt: '+str(exc)) from exc

def sha(path):
 digest=hashlib.sha256()
 with safe(path).open('rb') as stream:
  for chunk in iter(lambda:stream.read(1024*1024),b''):digest.update(chunk)
 return digest.hexdigest()
def syncdir(parent):
 if os.name!='nt':
  fd=os.open(parent,os.O_RDONLY)
  try:os.fsync(fd)
  finally:os.close(fd)

def atomic(path,value,expected=None):
 path=Path(path);safe(path)
 payload=(json.dumps(value,sort_keys=True,allow_nan=False)+'\n').encode()
 temp=path.parent/('.tmp-'+uuid.uuid4().hex)
 try:
  with temp.open('xb') as f:f.write(payload);f.flush();os.fsync(f.fileno())
  if expected is not None and sha(path)!=expected:raise ValueError('ledger CAS mismatch')
  os.replace(temp,path);syncdir(path.parent)
 finally:
  if temp.exists():temp.unlink()  # Our own temporary JSON only, NEVER assets.

class Store:
 def __init__(self,directory,context):self.directory=Path(directory);self.context=context;self.path=self.directory/'ledger.json';self.lock=self.directory/'.lock';self.fd=None
 def __enter__(self):
  # No directory creation/implicit empty ledger initialization.
  self.data=read(self.path)
  if type(self.data) is not dict or set(self.data)!={'schema','version','context','pending','history'} or self.data['schema']!='ccgs.fixture-ledger' or type(self.data['version']) is not int or self.data['version']!=1 or self.data['context']!=self.context or type(self.data['history']) is not list or self.data['pending'] is not None:raise ValueError('unknown/foreign/pending ledger; manual recovery required')
  self.fd=os.open(self.lock,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
  self.inode=os.fstat(self.fd).st_ino
  try:
   os.write(self.fd,json.dumps({'pid':os.getpid(),'token':uuid.uuid4().hex}).encode());os.fsync(self.fd);syncdir(self.directory)
   # Re-read after lock acquisition; no trusting a pre-lock snapshot.
   if read(self.path)!=self.data:raise ValueError('ledger changed while locking')
   self.expected=sha(self.path);return self
  except BaseException:self.__exit__(None,None,None);raise
 def __exit__(self,*unused):
  if self.fd is not None:
   os.close(self.fd);self.fd=None
   if self.lock.is_symlink() or self.lock.lstat().st_ino!=self.inode:raise ValueError('lock identity changed; manual recovery')
   self.lock.unlink();syncdir(self.directory)
 def update(self,value):
  if self.fd is None:raise ValueError('exclusive lock required')
  atomic(self.path,value,self.expected);self.data=value;self.expected=sha(self.path)
 def intent(self,attempt,details):
  if self.data['pending'] is not None:raise ValueError('pending operation')
  data=copy.deepcopy(self.data);data['pending']={'attempt':attempt,'details':details,'state':'intent'};self.update(data)
 def partial(self,reason,observed):
  if self.data['pending'] is None:raise ValueError('no pending intent')
  data=copy.deepcopy(self.data);data['pending'].update(state='partial',reason=reason,observed=observed);self.update(data)
 def complete(self,receipt):
  if self.data['pending'] is None:raise ValueError('no pending intent')
  data=copy.deepcopy(self.data);data['history'].append(receipt);data['pending']=None;self.update(data)
