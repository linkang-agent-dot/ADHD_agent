import sys,os,re
from pathlib import Path
sys.path.insert(0,'C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/X3Night')
from objects import *
refs=['16d192c47cc47f0ed64531afe55dcd33eee26e83','b7692a2e7470f8728c985b8340a76d35c3cf0500','9152db013a87413cc70f4b170ba21096d8d8512b','560f328a3a08610bae379e36410c861a8dfbe327']
root='Assets/Res/Unit/Role/MonsterMonopoly'
import json
a=available()
for r in refs:
 t=json.load(open(r[:8]+'.json'))
 data=dict(blobs({p:h for p,h in t.items() if h in a}))
 s=data[MARK].decode()
 ids={re.search(rb'^guid: (\w+)',b,re.M)[1].decode():p[:-5] for p,b in data.items() if p.endswith('.meta') and re.search(rb'^guid: (\w+)',b,re.M)}
 marks={ids[g]:int(k) for g,k in re.findall(r'- guid: ([a-f0-9]{32})\s+markType: (\d+)',s) if g in ids}
 print(r[:8],marks)
 if r not in refs[:2]:continue
 for p,b in data.items():
  if p.endswith(('.prefab','.mat','.asset','.controller')) and 'MonsterMonopoly' in p:
   links={}
   for i,l in enumerate(b.decode(errors='ignore').splitlines(),1):
    for g in re.findall('guid: (\\w+)',l):
     if g in ids and ids[g].startswith(root):links.setdefault(ids[g].split('/')[-1],i)
   if 'UIActv' in p or 'Nutcracker' in p:print(p.split('/')[-1],links)
  if p.endswith('.txt') and b'MonsterMonopoly' in b:print(p.split('/')[-1], [l for l in b.decode().splitlines() if 'MonsterMonopoly' in l][:3])
  if r==refs[1] and p.endswith(('.cs','.txt','.prefab','.asset')) and ('MonsterMonopoly' in p or p.startswith(BASE) or 'MarkConfig' in p):
   f=Path('dev')/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)

