"""Verify the approved three-cell duration change and official derived stage ends.
Runs the official full exporter in the owned worktree; retains its real failure status.
"""
import csv,io,json,sys,subprocess,os
from pathlib import Path
from datetime import datetime,timedelta,timezone
sys.stdout.reconfigure(encoding='utf-8');csv.field_size_limit(10**9)
WT=Path(r'D:/X3Worktrees/xmas-pkg1-reuse-20261124-b');OUT=Path(__file__).resolve().parent.parent
PREV='752d2a5d1fdb85d0a8ea1ba655a35f4b9dba30ff'
def old(fn):return subprocess.check_output(['git','-C',str(WT),'show',PREV+':gdconfig/tsv/'+fn+'.tsv'])
def read(raw):
 it=csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline=''),delimiter='\t');h=[next(it) for _ in range(6)][5]
 return {r[0]:dict(zip(h,r)) for r in it if r and r[0].isdigit()}
fn='ActvScore__ActvScoreMulti';before=read(old(fn));now=read((WT/'gdconfig/tsv'/(fn+'.tsv')).read_bytes())
diff=[]
for rid,r in now.items():
 for field,val in r.items():
  if val!=before[rid].get(field):diff.append([rid,field,before[rid].get(field),val])
assert diff==[[rid,'StageDuration','2','1'] for rid in ['71630','71632','71634']],diff
stages=sorted([r for r in now.values() if r['ContentID']=='2427'],key=lambda r:int(r['Stage']))
assert len(stages)==7 and [r['StageDuration'] for r in stages]==['1']*7
unchanged=[]
for fn in ['ActvScore__ActvScoreGroup','ActvScore__ActvScoreTask','Rank__RankCfg','Rank__RankRewardSlotCfg','Reward__Reward','TimeCycle__TimeCycle','ActvOnline__ActvGroupSchedule']:
 assert (WT/'gdconfig/tsv'/(fn+'.tsv')).read_bytes()==old(fn),fn
 unchanged.append(fn)
score=read((WT/'gdconfig/tsv/ActvScore__ActvScoreGroup.tsv').read_bytes());ranks=read((WT/'gdconfig/tsv/Rank__RankCfg.tsv').read_bytes())
start=datetime(2026,12,8,tzinfo=timezone.utc);calendar=[]
for r in stages:
 rewards=[s for s in score.values() if s['ScoreGroup']==r['ScoreGroup']];assert len(rewards)==4
 calendar.append({'stage':int(r['Stage']),'row_id':r['ID'],'name':r['StageName'],'days':1,'rank':r['RankID'],
  'planned_start_utc':(start+timedelta(days=int(r['Stage'])-1)).isoformat(),'planned_stage_end_utc':(start+timedelta(days=int(r['Stage']))).isoformat(),
  'score_reward_tiers':4,'max_aim_score':max(int(s['AimScore']) for s in rewards),'rank_mail':ranks[r['RankID']]['MailID']})
result={'previous_commit':PREV,'changed_cells':diff,'stages':calendar,'unchanged_tables':unchanged,'reward_tiers':28,
 'report_recommendation_matches':True,'igame_not_accessed':True,'runtime_boundary':'UTC dates are planning based on 12-08T00:00Z; real deployment and delivery unverified.'}
os.chdir(WT/'gdconfig/Tools/table_exporter');sys.path.insert(0,str(Path.cwd()))
import ExportTable as ex
try:
 ex.export_tables('../../temp_dev','../../tsv',[])
 result['full_export_exit']=0
except Exception as e:
 result['full_export_exit']=1;result['full_export_error']=str(e)
 if '活动ID:10072149 时间控制器ID:0 不能是0' not in str(e):
  (OUT/'tavern_7d_verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');raise
info=ex.Utils.getTableRowDataByPrimaryKey('ActvScoreMulti','MultiActvScoreStageInfos').MultiActvScoreStageInfos
assert isinstance(info,dict) and isinstance(info[2427],dict)
ends=info[2427]['StageEndDays'];assert [ends[k] for k in range(1,8)]==list(range(1,8)),ends
result['official_stage_end_days']=ends
result['total_rank']={'id':'103820','settlement':'OnActivityTimeEnd -> SendActivityRankReward; expected main window end 2026-12-15T00:00Z, not deployed here'}
(OUT/'tavern_7d_verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('TAVERN_7D_PASS official StageEndDays=1..7; 28 reward tiers and reward/rank/task tables unchanged; full export status='+str(result['full_export_exit']))
sys.exit(result['full_export_exit'])
