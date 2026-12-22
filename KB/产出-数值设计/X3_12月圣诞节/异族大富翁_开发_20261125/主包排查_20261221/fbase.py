from ml import *
import masterlib
out=Path('C:/ADHD_agent/tmp/Fletcher1221')
tip=(out/'tip').read_text().strip()
old=repo
branch='fix/fletcher-914-owner-skip-1221'
root='server/GameServer.Hotfix/PlayerMeta/Gift/'
ps=[root+'GiftMeta'+ext+'.cs' for ext in ('','.ChainPack','.API')]+['server/Tests/Gift/FletcherOwnerSkipTest.cs']
masterlib.repo=out
isogit.G=objects.G=out/'.git'
if not (out/'.git').exists():
 local('init','-q','-b',branch)
 local('remote','add','origin',url)
 local('config','remote.origin.promisor','true')
 local('config','remote.origin.partialclonefilter','blob:none')
 local('config','core.autocrlf','false')
 local('config','core.sparseCheckout','true')
 local('config','core.sparseCheckoutCone','false')
 (out/'.git/info/sparse-checkout').write_bytes(''.join('/'+p+'\n' for p in ps).encode())
 (out/'.git/objects/info/alternates').write_bytes(((old/'.git/objects').as_posix()+'\n').encode())
 (out/'.git/shallow').write_bytes((tip+'\n').encode())
 local('update-ref','refs/heads/'+branch,tip)
 local('read-tree',tip)
assert local('branch','--show-current').strip()==branch
os.chdir(out)
if __name__=='__main__':
 print(branch,local('log','-1','--format=%H'))
 print([Path(p).read_bytes()==git('show',tip+':'+p) for p in ps[:3]])
