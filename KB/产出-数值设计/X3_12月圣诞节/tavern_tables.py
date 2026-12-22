import sys,json
from pathlib import Path
root=Path(__file__).parent/'最佳酒馆7天可行性_20261119_证据';sys.path.insert(0,r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\钓鱼资源到位扫描_20261119_证据');from snapshot import Snapshot,PINS
PINS['df']='f0414c9c337251954935fc2a2064f15261f83c57';s=Snapshot('df');out={}
for p in json.loads((root/'stage_paths.json').read_text(encoding='utf-8'))['tables']:
 if not p.startswith('gdconfig/tsv/ActvScore__'):continue
 n=p[len('gdconfig/tsv/'):-4];rs=s.table(n);clean=[{k:v for k,v in r.items() if v and not k.startswith('列')} for r in rs];out[n]=clean;chosen=[r for r in clean if any(r.get(k) in {'725','727','131'} for k in ['_id','Group','GroupID','ContentID'])];print(n,'fields',list(clean[0]) if clean else [],'selected',json.dumps(chosen[:15],ensure_ascii=False)[:3000])
(root/'score_tables_df_all.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');s.close()
