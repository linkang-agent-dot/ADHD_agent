import os
from pathlib import Path
import subprocess
root=Path(r'D:\X3Worktrees\cardbook-prestige-master-20261120')
def git(*args,**kwargs):return subprocess.run(['git','-C',str(root),*args],check=True,**kwargs)
assert subprocess.check_output(['git','-C',str(root),'status','--porcelain'])==b''
assert subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD']).strip()==b'b1fe0c40f05fab118250ff14128956eaa829554f'
assert subprocess.check_output(['git','-C',str(root),'rev-parse','origin/master']).strip()==b'277e60170f78f37bee7d3eb047afdad890ed7ebb'
git('branch','backup/cardbook-prestige-master-pre-refresh-20261120','HEAD')
git('switch','--detach','HEAD',env=dict(os.environ,GIT_LFS_SKIP_SMUDGE='1'))
git('branch','-f','feature/cardbook-prestige-master-20261120','origin/master')
git('switch','feature/cardbook-prestige-master-20261120',env=dict(os.environ,GIT_LFS_SKIP_SMUDGE='1'))
print('Old commits preserved on backup branch; unpublished source branch now starts at current master. No TSV commit replay.')
