import sys,subprocess,json
from pathlib import Path
ROOT=Path(__file__).parent/'最佳酒馆7天可行性_20261119_证据';sys.path.insert(0,r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\钓鱼资源到位扫描_20261119_证据');from snapshot import Snapshot,PINS,REPO
PINS['df']='f0414c9c337251954935fc2a2064f15261f83c57';s=Snapshot('df');names=[p for p in s.tree if p.startswith('gdconfig/tsv/') and any(x in p.lower() for x in ['stage','actvrank','actvscore'])];print('TABLES',names)
paths=subprocess.check_output(['git','-C',str(REPO),'ls-tree','-r','--name-only',s.sha,'server','client/Assets/Scripts']).decode().splitlines();ps=[p for p in paths if p.endswith('.cs') and any(x in p for x in ['MultiStage','SingleStage','ActivityScore','ActivityRank'])];print('CODES',ps)
for p in ps:
 raw=subprocess.check_output(['git','-C',str(REPO),'show',s.sha+':'+p]);dst=ROOT/'source'/'df'/p;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(raw)
(ROOT/'stage_paths.json').write_text(json.dumps({'tables':names,'codes':ps},ensure_ascii=False,indent=2),encoding='utf-8');s.close()
