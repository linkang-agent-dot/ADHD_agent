"""Read-only best tavern 7-day source intake at pinned refs."""
import sys,json,re,subprocess
from pathlib import Path
ROOT=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\最佳酒馆7天可行性_20261119_证据');ROOT.mkdir(exist_ok=True)
sys.path.insert(0,r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\钓鱼资源到位扫描_20261119_证据')
from snapshot import Snapshot,PINS,REPO
PINS['df']='f0414c9c337251954935fc2a2064f15261f83c57'
allout={}
for b in ['df','audit']:
 s=Snapshot(b);acts=[{k:v for k,v in r.items() if v and not k.startswith('列')} for r in s.table('ActvOnline__ActvOnline') if r['_id'] in {'10071707','10071708'}];out={'sha':s.sha,'activities':acts,'table_candidates':[],'code_candidates':[]}
 print(b,'ACTIVITY',json.dumps(acts,ensure_ascii=False),flush=True)
 for p in s.tree:
  if p.startswith('gdconfig/tsv/') and any(x in p.lower() for x in ['tavern','recruit','pub','customer']):out['table_candidates'].append(p)
 # Server filenames, not content scan.
 paths=subprocess.check_output(['git','-C',str(REPO),'ls-tree','-r','--name-only',s.sha,'server']).decode().splitlines()
 paths+=[p for p in s.tree if p.endswith('.cs')]
 out['code_candidates']=[p for p in paths if p.endswith('.cs') and any(x in p.rsplit('/',1)[-1].lower() for x in ['tavern','recruit','bestpub','customer'])]
 print('TABLES',out['table_candidates'],flush=True);print('CODES',out['code_candidates'][:70],flush=True)
 allout[b]=out;s.close()
(ROOT/'intake.json').write_text(json.dumps(allout,ensure_ascii=False,indent=2),encoding='utf-8')
