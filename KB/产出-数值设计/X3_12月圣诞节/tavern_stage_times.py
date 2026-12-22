import sys,json,subprocess
from pathlib import Path
root=Path(__file__).parent/'最佳酒馆7天可行性_20261119_证据';sys.path.insert(0,r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\钓鱼资源到位扫描_20261119_证据');from snapshot import Snapshot,PINS,REPO
PINS['df']='f0414c9c337251954935fc2a2064f15261f83c57';s=Snapshot('df');ps=[p for p in s.tree if p.endswith('.cs') and 'ActvScore' in p.rsplit('/',1)[-1] and 'CfgProtos' not in p];print('extensions',ps)
for p in ps:
 t=s.text(p);dst=root/'source'/'df'/p;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_text(t,encoding='utf-8')
 if 'StageEndDays' in t:print('StageEndDays',p,[(i,l.strip()) for i,l in enumerate(t.splitlines(),1) if any(k in l for k in ['StageDuration','StageEndDays','totalDay','stageEndDay'])])
rs=[{k:v for k,v in r.items() if v and not k.startswith('列')} for r in s.table('Rank__RankRewardSlotCfg') if r.get('RankType') in {'131',*[str(x) for x in range(601,608)]}];print('rankreward rows',len(rs),'first',rs[:2]);(root/'rank_rewards_correct.json').write_text(json.dumps(rs,ensure_ascii=False,indent=2),encoding='utf-8');s.close()
