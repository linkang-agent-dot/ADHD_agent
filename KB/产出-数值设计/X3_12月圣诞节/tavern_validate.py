"""Fresh arithmetic, source-row and branch-equivalence verification for the one-page note."""
import json,hashlib,datetime
from pathlib import Path
root=Path(__file__).parent/'最佳酒馆7天可行性_20261119_证据';c=json.loads((root/'computed_feasibility.json').read_text(encoding='utf-8'));d=json.loads((root/'selected_tables.json').read_text(encoding='utf-8'));checks=[]
def ok(n,v):
 checks.append({'name':n,'pass':bool(v)})
 if not v:raise AssertionError(n)
ok('7 stages total10 vs7',sum(r['duration'] for r in c['old_stages'])==10 and sum(r['duration'] for r in c['new_stages'])==7 and len(c['new_stages'])==7)
ok('7days truncates after stage5',[r['stage'] for r in c['old_stages'] if r['start_day']<7]==[1,2,3,4,5])
ok('exact3 time changes',[(r['id'],r['physical_line'],r['old'],r['new']) for r in c['required_duration_changes']]==[('7273',96,'2','1'),('7275',98,'2','1'),('7277',100,'2','1')])
ok('5 key code blobs equal',len(c['critical_code_equivalence'])==5 and all(r['identical'] for r in c['critical_code_equivalence']))
for table in ['ActvScore__ActvScoreMulti','ActvScore__ActvScoreGroup','ActvScore__ActvScoreTask','Rank__RankCfg','Rank__RankRewardSlotCfg']:
 ok('branches same '+table,d['df']['tables'][table]==d['audit']['tables'][table])
for b in ['df','audit']:
 ts=d[b]['tables'];rows=[r for r in ts['ActvScore__ActvScoreGroup'] if r['ScoreGroup'].startswith('727')]
 ok(b+' 28 stage reward tiers',len(rows)==28)
 rank={r['ID']:r for r in ts['Rank__RankCfg']};ok(b+' rank131 zero/601..607 1000',rank['131'].get('RankCondition','0')=='0' and all(rank[str(k)]['RankCondition']=='1000' for k in range(601,608)))
 ok(b+' both manual TC0',all(r['TimeController']=='0' for r in ts['ActvOnline__ActvOnline']))
ok('12 optional gates, not recommended as required',len(c['optional_not_recommended_automatic_threshold_changes'])==12)
ok('stock token and minute rounding',(24*3000>=70000 and 23*3000<70000 and 5385*13>=70000 and 5384*13<70000))
a=datetime.datetime.fromisoformat(c['operational_window_UTC']['start_inclusive'].replace('Z','+00:00'));b=datetime.datetime.fromisoformat(c['operational_window_UTC']['end_exclusive'].replace('Z','+00:00'));ok('window7x24',(b-a).total_seconds()==7*86400)
p=root.parent/'最佳酒馆7天可行性_20261119.md';text=p.read_text(encoding='utf-8');ok('report has required conclusion','必须额外改3个' in text and '不要原地改黑五727' in text and '未查玩家库存' in text and '本轮只读' in text)
(root/'validation.json').write_text(json.dumps({'checks':checks,'passed':len(checks),'failed':0,'report_sha256':hashlib.sha256(p.read_bytes()).hexdigest()},ensure_ascii=False,indent=2),encoding='utf-8');print('Checks passed',len(checks),'sha',hashlib.sha256(p.read_bytes()).hexdigest())
