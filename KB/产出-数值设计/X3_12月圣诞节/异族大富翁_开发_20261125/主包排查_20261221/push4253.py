from v4253 import *
verify()
import masterlib
tip=local('rev-parse','origin/master').strip()
assert tip=='d13fc5dd096ec1009670c15ad86993075bb6ab36'
old=repo
masterlib.repo=out
if not (out/'.git').exists():
 local('init','-q','-b',branch)
 local('remote','add','origin',url)
 local('config','remote.origin.promisor','true')
 local('config','remote.origin.partialclonefilter','blob:none')
 local('config','core.autocrlf','false')
 (out/'.git/objects/info/alternates').write_bytes(((old/'.git/objects').as_posix()+'\n').encode())
 (out/'.git/shallow').write_bytes((tip+'\n').encode())
 local('update-ref','refs/heads/'+branch,tip)
 local('read-tree',tip)
assert local('branch','--show-current').strip()==branch
isogit.G=objects.G=out/'.git'
os.chdir(out)
if local('rev-parse','HEAD').strip()==tip:
 local('add','--',*ps)
 stats=local('diff','--cached','--numstat')
 print(stats)
 assert sorted(l.split('\t')[0:2] for l in stats.splitlines())==[['1','1'],['2','2'],['2','2']]
 print(local('commit','-m','X3NEW-4253 明确柳柳终结触发条件及航海屏障抵消效果，修正技能与礼包多语言说明')[:180])
head=local('log','-1','--format=%H').strip()
print(head)
assert local('rev-parse','HEAD^').strip()==tip
git('push','origin','refs/heads/'+branch+':refs/heads/'+branch)
assert git('ls-remote','origin','refs/heads/'+branch).decode().split()[0]==head
print('[PUSH-VERIFY]',head)
