from fbase import *
local('add','--sparse','--',*ps)
print(local('diff','--cached','--stat'))
local('diff','--cached','--check')
if local('rev-parse','HEAD').strip()==tip:
 assert set(local('diff','--cached','--name-only').splitlines())==set(ps)
 print(local('commit','-m','X3NEW-圣诞返场：弗莱彻糖杖小红帽永久持有者跳过典藏首档')[:150])
head=local('log','-1','--format=%H').strip()
print(head)
assert local('rev-parse','HEAD^').strip()==tip
git('push','origin','refs/heads/'+branch+':refs/heads/'+branch)
assert git('ls-remote','origin','refs/heads/'+branch).decode().split()[0]==head
print('[PUSH-VERIFY]',head)
