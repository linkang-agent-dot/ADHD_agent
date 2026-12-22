from objects import *
h='d989dc06b6278ddddb6dd284df319c7bdf278ed7'
t=tree(h)
sel={p:k for p,k in t.items() if 'XmasCannon_GuidePoster' in p or p.endswith(('.cs','.prefab')) and ('MonsterMonopoly' in p or 'XmasCannon' in p or '/VideoPlay/' in p or p.endswith(('AssetBundleCollect.cs','/Tools.cs')))}
from df import api
import base64
for k in set(sel.values())-available():
 b=base64.b64decode(api(2859,'/repository/blobs/'+k)['content'])
 assert git('hash-object','-w','--stdin',inp=b).decode().strip()==k
w=Path('C:/x3p-wt-df-video-1217')
if not w.exists():
 git('worktree','add','--no-checkout','-b','fix/df-video-1217',str(w),h)
if w.exists():
 def run(*a):sp.run(['git','-C',str(w),*a],env=dict(os.environ,GIT_LFS_SKIP_SMUDGE='1',GIT_NO_LAZY_FETCH='1'),check=True)

 run('sparse-checkout','set','--no-cone',*['/client/'+p for p in sel],'/client/Assets/Res/UI/Spirits/XmasCannon/XmasCannon_GuidePoster*')
 run('read-tree','-mu','HEAD')
print(len(sel))




