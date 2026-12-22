from ml import *
oid=Path('oid').read_text().strip()
head=local('rev-parse','HEAD').strip()
assert head.startswith('a01acc08') and local('branch','--show-current').strip()==branch
os.chdir(repo)
tip=api('/repository/branches/master')['commit']['id']
assert tip=='c906729208097cb07d29aadddfb0d53814125a0c'
print('lfs',oid)
git('lfs','push','--object-id','origin',oid)
print('lfs uploaded')
git('push','origin','refs/heads/'+branch+':refs/heads/'+branch)
assert git('ls-remote','origin','refs/heads/'+branch).decode().split()[0]==head
print('[PUSH-VERIFY]',branch,head)

