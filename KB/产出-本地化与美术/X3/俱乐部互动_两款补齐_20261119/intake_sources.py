import json,sys,subprocess
from pathlib import Path
ROOT=Path(__file__).parent
sys.path.insert(0,r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\钓鱼资源到位扫描_20261119_证据')
from snapshot import Snapshot,PINS
from audit_resources import Audit
PINS['df']=subprocess.check_output(['git','-C',r'C:\x3-project','rev-parse','origin/dev_festival']).decode().strip()
a=Audit('df');s=a.s;out={'df':PINS['df'],'skins':[]}
for r in s.table('Hero__HeroSkin'):
 if r['_id'] in ['103603','103602','101705','101703','101704','103405']:
  d={'row':r,'fullbody':a.checkdk(r['DK_Fullbody']),'entrance':a.checkdk(r.get('DK_Video',''))}
  out['skins'].append(d)
  print(r['_id'],r['Name']);print(json.dumps({'fullbody':d['fullbody'],'entrance':d['entrance']},ensure_ascii=False)[:2500])
out['related_paths']=[p for p in s.tree if any(q in p for q in ['H36Skin03','H17Skin05','103603','101705','Mask1036','Mask1017'])]
(ROOT/'intake_sources.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print('RELATED',json.dumps(out['related_paths'][:75],ensure_ascii=False))
s.close()


