from fbase import *
(out/'.git/objects/info/alternates').write_bytes(((old/'.git/objects').as_posix()+'\n').encode())
ls=sp.check_output(['git','ls-files','-z']).split(b'\0')
sel=set(p.encode() for p in ps)
to_skip=b''.join(p+b'\0' for p in ls if p and p not in sel and not Path(os.fsdecode(p)).is_file())
local('update-index','--skip-worktree','-z','--stdin',inp=to_skip)
print('sparse set',to_skip.count(b'\0'),flush=True)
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
