import sys,json,subprocess
from pathlib import Path
root=Path(__file__).parent/'最佳酒馆7天可行性_20261119_证据';sys.path.insert(0,r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\钓鱼资源到位扫描_20261119_证据');from snapshot import Snapshot,PINS,REPO
PINS['df']='f0414c9c337251954935fc2a2064f15261f83c57';allout={}
for b in ['df','audit']:
 s=Snapshot(b);out={};names=['ActvScore__ActvScoreMulti','ActvScore__ActvScoreGroup','ActvScore__ActvScoreTask','ActvScore__ActvScoreMultiServer','Rank__RankCfg','Rank__RankRewardSlotCfg','ActvOnline__TimeCycle','ActvOnline__ActvOnline','Rule__Rule','Pack__PackPrice']
 for n in names:
  rows=s.table(n)
  if n.endswith('ActvScoreMulti'):rs=[r for r in rows if r.get('ContentID') in {'725','727'}]
  elif n.endswith('ActvScoreGroup'):rs=[r for r in rows if r.get('ScoreGroup') in {str(x) for x in list(range(7251,7258))+list(range(7271,7278))}]
  elif n.endswith('RankCfg'):rs=[r for r in rows if r['_id'] in {'131',*[str(x) for x in range(601,608)]}]
  elif n.endswith('ActvOnline'):rs=[r for r in rows if r['_id'] in {'10071707','10071708'} or '圣诞' in r.get('ActvName','') and r.get('ActvType')=='7']
  elif n.endswith('ActvScoreTask'):rs=[r for r in rows if r['_id'] in {'1801','100','101','102','103','104','201','203','210','211','212','213','1603'}]
  elif n.endswith('TimeCycle'):rs=[]
  elif n.endswith('PackPrice'):rs=rows[:3]
  else:rs=rows if 'MultiServer' in n else []
  out[n]=[{k:v for k,v in r.items() if v and not k.startswith('列')} for r in rs]
 ids={r['RankType'] for r in out['Rank__RankCfg'] if r.get('RankType')};out['Rank__RankRewardSlotCfg']=[{k:v for k,v in r.items() if v and not k.startswith('列')} for r in s.table('Rank__RankRewardSlotCfg') if r.get('RankType') in ids]
 # Exact common helper source names, not repository-wide content scan.
 paths=[p for p in s.tree if p.endswith('.cs') and ('ActivityUtils' in p.rsplit('/',1)[-1] or p.rsplit('/',1)[-1] in ['ActvScoreMulti.cs','TaskManager.cs','ActivityMeta.ActivityStage.cs','ActivityMeta.Stage.cs','ShipConst.cs'])]
 for p in paths:
  dest=root/'source'/b/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(s.get(p))
 if b=='df':print('RANKS',json.dumps(out['Rank__RankCfg'],ensure_ascii=False));print('MULTISERVER',json.dumps(out['ActvScore__ActvScoreMultiServer'],ensure_ascii=False));print('UTILS',paths);print('PRICE',out['Pack__PackPrice'])
 allout[b]={'sha':s.sha,'tables':out,'helper_paths':paths};s.close()
(root/'selected_tables.json').write_text(json.dumps(allout,ensure_ascii=False,indent=2),encoding='utf-8')
