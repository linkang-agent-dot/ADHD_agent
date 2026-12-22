from pathlib import Path
from prefab_tools import parse,geometry,scan_meta_guids,SHA
import subprocess,json
R=Path(__file__).parent;path='client/Assets/Res/UI/Prefab/FishingGame/UIActivityFishGame.prefab';raw=subprocess.check_output(['git','-C','C:/x3-project','show',SHA+':'+path]).decode('utf-8-sig');snap=parse(raw);geo=geometry(snap);rows=[];wanted=set()
for t,n in snap['nodes'].items():
 if 'BtnBook' in n['path']:
  rows.append({**n,'geometry':geo[t]})
  for c in n['components']:
   if c.get('m_Sprite',{}).get('guid'):wanted.add(c['m_Sprite']['guid'])
cache=json.loads((R/'guid-map.json').read_text(encoding='utf-8'));mapping=scan_meta_guids(wanted,Path('C:/x3-project/client/Assets/Res/UI'),cache)
out={'source':path,'basis':SHA,'nodes':rows,'sprites':{g:mapping.get(g)for g in wanted}};(R/'book-entry-proof.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
for n in rows:
 print(n['path'],n['geometry']);print([{k:v for k,v in c.items()if k in ['m_Sprite','m_Text','m_FontSize','m_Enabled','m_Color']}for c in n['components']])
print(out['sprites'])
