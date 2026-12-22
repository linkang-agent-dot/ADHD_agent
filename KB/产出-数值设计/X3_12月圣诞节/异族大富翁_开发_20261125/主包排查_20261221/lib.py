from proj import *
import isogit,objects
branch='fix/monster-monopoly-retire-3d-1221'
repo=Path('cleanup').resolve()
orig=G
repo.mkdir(exist_ok=True)
def local(*args,inp=None):
 r=sp.run(['git','-C',str(repo),*args],input=inp,capture_output=True,env=dict(os.environ,GIT_LFS_SKIP_SMUDGE='1',GIT_NO_LAZY_FETCH='1'))
 if r.returncode:raise RuntimeError((args[0],re.sub('https?://\\S+','***',r.stderr.decode(errors='replace')[:320])))
 return r.stdout.decode('utf8',errors='replace')
if not (repo/'.git').exists():
 local('init','-q','-b',branch)
 local('remote','add','origin',url)
 local('config','remote.origin.promisor','true')
 local('config','remote.origin.partialclonefilter','blob:none')
isogit.G=objects.G=repo/'.git'
ref=refs[2]
def get(hashes):
 alt=Path('sizes.git').resolve()
 (repo/'.git/objects/info/alternates').write_text((alt/'objects').as_posix()+'\n'+(orig/'objects').as_posix()+'\n',encoding='utf8',newline='\n')
 miss=list(set(hashes)-available())
 isogit.G=alt
 for i in range(0,len(miss),400):
  git('fetch','--quiet','--no-write-fetch-head','--no-tags','--depth=1','--no-auto-maintenance','--filter=blob:none','origin',*miss[i:i+400])
 isogit.G=repo/'.git'
if __name__=='__main__':

 print(local('rev-parse','origin/dev_festival'))
 assert local('rev-parse','origin/dev_festival').strip()==ref
 tt=tree(ref)
 allfiles={p:x.split()[2] for line in git('ls-tree','-rz',ref).decode().split(chr(0)) if line for x,p in [line.split('\t',1)] if ' blob ' in x}
 Path('allfiles.json').write_text(json.dumps(allfiles))
 pick=[p for p in allfiles if p.endswith(('/displaykey/SKILL.md','displaykey.md','/displaykey_gate.py','/Display_Role.asset','/Path_Role.asset','/ActvMonsterMonopolyMonster.bytes','/MonsterMonopolyModelImporter.cs')) or p=='AGENTS.md' or p.startswith('client/'+root+'/Role_MonsterMonopoly')]
 print(len(pick),flush=True)
 pick.extend(p for p in allfiles if p.startswith('gdconfig/tsv/ActvMonsterMonopolyMonster'))
 get([allfiles[p] for p in pick])
 local('config','core.longpaths','true')
 local('config','core.sparseCheckout','true')
 local('config','core.sparseCheckoutCone','false')
 (repo/'.git/info/sparse-checkout').write_bytes(''.join('/'+p+'\n' for p in pick).encode())
 local('checkout','-b',branch,'origin/dev_festival')
 print(local('status','--short','-b'))
