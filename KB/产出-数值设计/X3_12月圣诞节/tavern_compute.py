import sys,json,subprocess,re,hashlib,datetime
from pathlib import Path
root=Path(__file__).parent/'最佳酒馆7天可行性_20261119_证据';sys.path.insert(0,r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\钓鱼资源到位扫描_20261119_证据');from snapshot import Snapshot,PINS,REPO
PINS['df']='f0414c9c337251954935fc2a2064f15261f83c57';d=json.loads((root/'selected_tables.json').read_text(encoding='utf-8'));rootcfg=d['df']['tables'];stages=[r for r in rootcfg['ActvScore__ActvScoreMulti'] if r['ContentID']=='727'];old=[];new=[];day=0
for r in stages:
 dur=int(r['StageDuration']);old.append({'stage':int(r['Stage']),'id':r['ID'],'name':r['StageName'],'duration':dur,'start_day':day,'end_day_exclusive':day+dur,'line':r['_line']});day+=dur
for i,r in enumerate(stages):new.append({'stage':i+1,'id':r['ID'],'duration':1,'start_day':i,'end_day_exclusive':i+1,'date':str(datetime.date(2026,12,8)+datetime.timedelta(days=i))})
assert day==10 and sum(r['duration'] for r in new)==7
change=[{'table':'ActvScore__ActvScoreMulti','id':r['ID'],'physical_line':r['_line'],'field':'StageDuration','old':r['StageDuration'],'new':'1'} for r in stages if r['StageDuration']=='2'];assert len(change)==3
critical=['client/Assets/Scripts/CSShared/Common/Utils/ActivityUtils.cs','client/Assets/Scripts/CSSharedHotfix/Game/Activity/ActivityTriggerConditions/MultiStageScoreRankCondition.cs','server/CenterServer.Hotfix/CrossServerActivityMeta/CrossServerActivityRankMeta.cs','server/GameServer.Hotfix/ServerActivityMeta/ServerActivityRankMeta.cs','gdconfig/Tools/table_exporter/def/actvscoremulti_def.py'];eq=[]
for p in critical:
 ids={b:subprocess.check_output(['git','-C',str(REPO),'rev-parse',PINS[b]+':'+p]).decode().strip() for b in ['df','audit']};eq.append({'path':p,'blobs':ids,'identical':len(set(ids.values()))==1})
 for b in ['df','audit']:
  dest=root/'source'/b/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(subprocess.check_output(['git','-C',str(REPO),'show',PINS[b]+':'+p]))
# Correct RankRewardSlot route uses RankCfg.ID, not the RankType enum12.
for b in ['df','audit']:
 s=Snapshot(b);d[b]['tables']['Rank__RankRewardSlotCfg']=[{k:v for k,v in r.items() if v and not k.startswith('列')} for r in s.table('Rank__RankRewardSlotCfg') if r.get('RankType') in {'131',*[str(x) for x in range(601,608)]}];s.close()
(root/'selected_tables.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
optional=[]
for r in rootcfg['ActvScore__ActvScoreGroup']:
 if r.get('ScoreGroup') in {'7273','7275','7277'}:optional.append({'id':r['ID'],'line':r['_line'],'old':int(r['AimScore']),'new_half':int(r['AimScore'])//2})
out={'pins':PINS,'old_stages':old,'new_stages':new,'required_duration_changes':change,'optional_not_recommended_automatic_threshold_changes':optional,'critical_code_equivalence':eq,'total_rank_min_score':rootcfg['Rank__RankCfg'][0].get('RankCondition','0'),'rank_stage_min_score':1000,'gates':{r['ScoreGroup']:[int(x['AimScore']) for x in rootcfg['ActvScore__ActvScoreGroup'] if x['ScoreGroup']==r['ScoreGroup']] for r in stages},'no_daily_fixed_points_or_cap':'MultiStage SetTaskProgress:Score*progress,GetTaskProgress0,IsCompleted false；ActvScoreTask无日上限字段','operational_window_UTC':{'start_inclusive':'2026-12-08T00:00:00Z','end_exclusive':'2026-12-15T00:00:00Z','display_dates':'12-08~12-14'},'examples':{'70000_points_legendary_tokens':(70000+2999)//3000,'70000_points_speedup_minutes':(70000+12)//13,'50000_points_diamonds':50000,'1000_stage_rank_legendary_token':1}}
(root/'computed_feasibility.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print('Required',change,'code same',[e['identical'] for e in eq],'optional',len(optional),'old/new',10,7)
