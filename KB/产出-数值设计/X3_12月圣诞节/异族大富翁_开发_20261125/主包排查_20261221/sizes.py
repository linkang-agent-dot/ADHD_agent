import sys,os,re
from pathlib import Path
sys.path.insert(0,'C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/X3Night')
from objects import *
refs=['16d192c47cc47f0ed64531afe55dcd33eee26e83','b7692a2e7470f8728c985b8340a76d35c3cf0500','9152db013a87413cc70f4b170ba21096d8d8512b','560f328a3a08610bae379e36410c861a8dfbe327']
root='Assets/Res/Unit/Role/MonsterMonopoly'
import isogit,objects,json
t=json.load(open(refs[1][:8]+'.json'))
h={p:k for p,k in t.items() if p.startswith(root) and p.endswith(('.jpg','.fbx'))}
url=git('remote','get-url','origin').decode().strip()
isogit.G=objects.G=Path('sizes.git').resolve()
if not isogit.G.exists():
 git('init','--bare');git('remote','add','origin',url);git('config','remote.origin.promisor','true')
git('fetch','--no-tags','--no-write-fetch-head','--no-auto-maintenance','--depth=1','--filter=blob:none','origin',*h.values())
print([(p.split('/')[-1],b[-20:]) for p,b in blobs(h)])
Path('sizes.json').write_text(json.dumps({p:int(re.search(rb'size (\d+)',b)[1]) for p,b in blobs(h)}))
