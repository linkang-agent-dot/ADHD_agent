from isogit import git,G
from pathlib import Path
import re,os,subprocess as sp
REF='2adecb17dfbd2c27bcefffd6cc0f2c21a6fb3b5f'
BASE='Assets/GameMainLogicEditor/Build/AssetBundleCollect/'
MARK='Assets/TFWConfig/BuildConfig/BundleMarkConfig.asset'
def tree(ref):
 data=git('ls-tree','-rz',ref,'client/Assets').decode().split('\0')
 return {p[7:]:x.split()[2] for line in data if line for x,p in [line.split('\t',1)] if ' blob ' in x}
def available():
 return set(git('cat-file','--batch-check=%(objectname)','--batch-all-objects','--unordered').decode().splitlines())
def load(ids):
 miss=list(set(ids)-available())
 for i in range(0,len(miss),2500):
  git('fetch','--quiet','--no-tags','--no-write-fetch-head','--no-auto-maintenance','--filter=blob:none','--stdin','origin',inp=('\n'.join(miss[i:i+2500])+'\n').encode())
  if len(miss)>2500:print(i+len(miss[i:i+2500]),'/',len(miss),flush=True)
def blobs(files):
 load(files.values())
 import tempfile
 with tempfile.TemporaryFile() as inp:
  inp.write(''.join(k+'\n' for k in files.values()).encode());inp.seek(0)
  with sp.Popen(['git','--git-dir',str(G),'cat-file','--batch'],stdin=inp,stdout=sp.PIPE,stderr=sp.DEVNULL,creationflags=sp.CREATE_NO_WINDOW,env=dict(os.environ,GIT_NO_LAZY_FETCH='1')) as proc:
   buf=proc.stdout
   for p,k in files.items():
    line=buf.readline().split()
    if len(line)!=3 or line[0].decode()!=k:raise RuntimeError('missing '+p)
    b=buf.read(int(line[2]));buf.read(1)
    yield p,b
   if proc.wait():raise RuntimeError('cat-file failed')

