import sys,os,re
from pathlib import Path
sys.path.insert(0,'C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/X3Night')
from objects import *
refs=['16d192c47cc47f0ed64531afe55dcd33eee26e83','b7692a2e7470f8728c985b8340a76d35c3cf0500','9152db013a87413cc70f4b170ba21096d8d8512b','560f328a3a08610bae379e36410c861a8dfbe327']
root='Assets/Res/Unit/Role/MonsterMonopoly'
import json
t=json.load(open(refs[1][:8]+'.json'));a=available()
d=dict(blobs({p:h for p,h in t.items() if p.startswith(root+'/Role_Monster') and h in a}))
sizes={p:len(b) for p,b in d.items()};sizes.update(json.load(open('sizes.json')))
for n in ['Krampus','Yeti','Nutcracker']:
 f={p.split('/')[-1]:v for p,v in sizes.items() if 'Monopoly'+n in p}
 print(n,round(sum(f.values())/2**20,4),round(sum(v for p,v in f.items() if not p.endswith('.meta'))/2**20,4),[(p,round(v/2**20,3)) for p,v in f.items() if v>=2**20])
print('all',sum(sizes.values())/2**20,'non-meta',sum(v for p,v in sizes.items() if not p.endswith('.meta'))/2**20)
for r in refs:
 u=json.load(open(r[:8]+'.json'));print(r[:8],sum(t[p]!=u.get(p) for p in sizes))
print('ext',[(ext,round(sum(v for p,v in sizes.items() if p.endswith(ext))/2**20,2)) for ext in ['.fbx','.anim','.jpg','.meta']])
print('all files', [p.split('/')[-1] for p in tree(refs[1]) if p.startswith(root+'/Role_MonsterMonopolyYeti/') and p not in sizes])

