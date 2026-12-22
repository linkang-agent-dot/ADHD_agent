from objects import *
from df import api
import base64
h=api(2859,'/repository/branches/dev_festival')['commit']['id']
from isogit import sync
if h not in available():sync(h)
t=tree(h)
w=Path('C:/x3p-wt-video-final1217')
patch=Path('fix-result/DF-video.patch').resolve()
paths=sp.check_output(['git','-C','C:/x3p-wt-df-video-1217','diff','--cached','--name-only','--no-renames']).decode().splitlines()
sel={p:k for p,k in t.items() if 'client/'+p in paths or 'img_regatta_ti_exp.png' in p or 'XmasCannon_Icon_ExperienceRing.png' in p or '/XmasCannon/' in p and p.endswith('.cs')}
for k in set(sel.values())-available():
 b=base64.b64decode(api(2859,'/repository/blobs/'+k)['content'])
 assert git('hash-object','-w','--stdin',inp=b).decode().strip()==k
print(h,[(p,k[:10]) for p,k in sel.items() if 'ExperienceRing' in p or 'regatta_ti_exp' in p])
if not w.exists():
 git('worktree','add','--no-checkout','-b','fix/df-video-final1217',str(w),h)
 def run(*a):sp.run(['git','-C',str(w),*a],env=dict(os.environ,GIT_LFS_SKIP_SMUDGE='1',GIT_NO_LAZY_FETCH='1'),check=True)
 run('sparse-checkout','set','--no-cone',*['/client/'+p for p in sel],*['/'+p for p in paths if p[7:] not in sel])
 run('read-tree','-mu','HEAD')
 run('apply','--index','--check',str(patch))
 run('apply','--index',str(patch))

