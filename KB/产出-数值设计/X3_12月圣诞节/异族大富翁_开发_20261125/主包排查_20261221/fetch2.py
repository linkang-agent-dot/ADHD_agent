import sys,os,re
from pathlib import Path
sys.path.insert(0,'C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/X3Night')
from objects import *
refs=['16d192c47cc47f0ed64531afe55dcd33eee26e83','b7692a2e7470f8728c985b8340a76d35c3cf0500','9152db013a87413cc70f4b170ba21096d8d8512b','560f328a3a08610bae379e36410c861a8dfbe327']
root='Assets/Res/Unit/Role/MonsterMonopoly'
import isogit,objects,inspect
def report(r):
 print(re.sub(r'https?://\S+|\S{40,}', '***',r.stderr.decode(errors='replace'))[-400:],flush=True)
isogit.report=report
exec(inspect.getsource(isogit.git).replace('if r.returncode:raise','if r.returncode:report(r);raise'),vars(isogit))
objects.git=isogit.git
for ref in refs:
 try:
  if ref not in available():git('fetch','--no-tags','--no-write-fetch-head','--no-auto-maintenance','--depth=1','--filter=blob:none','origin',ref)
  print(git('log','-1','--format=%h %as %s',ref).decode().strip(),flush=True)
  t=tree(ref)
  want={p:h for p,h in t.items() if p in [MARK,'Assets/Res.meta','Assets/Res/Unit.meta','Assets/Res/Unit/Role.meta',root+'.meta','Assets/Res/UI.meta','Assets/Res/UI/Prefab.meta','Assets/Res/UI/Prefab/MonsterMonopoly.meta'] or p.startswith(root+'/') and p.endswith(('.meta','.prefab','.asset','.mat','.anim','.fbx','.jpg')) or p.endswith('UIActvMonsterMonopoly.prefab') or p.startswith(BASE) and p.endswith(('.cs','.txt')) or p.endswith('BundleMarkConfig.cs') or 'MonsterMonopoly' in p and p.endswith('.cs')}

  import json
  Path(ref[:8]+'.json').write_text(json.dumps(want))
  print(len(want),len(set(want.values())-available()),flush=True)
  load(want.values())
 except Exception as e:print(str(e)[:110])
