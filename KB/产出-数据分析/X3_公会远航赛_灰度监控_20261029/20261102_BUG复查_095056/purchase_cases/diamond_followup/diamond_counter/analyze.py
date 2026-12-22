import sys
sys.dont_write_bytecode=True
import pathlib,json,csv,datetime as dt,collections,hashlib
R=pathlib.Path(__file__).parent;TZ=dt.timezone(dt.timedelta(hours=8))
def read(n):return json.loads((R/n).read_text(encoding='utf-8'))
def save(n,x):(R/n).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
def tsv(name):
 with (R/'source'/name).open(encoding='utf-8-sig',newline='') as f:
  rows=list(csv.reader(f,delimiter='\t'))
 start=next(i for i,r in enumerate(rows) if r and r[0]=='ID')
 return [dict(zip(rows[start],r)) for r in rows[start+1:] if r and r[0].isdigit()]
cfg=[r for r in tsv('ActvGuildRegatta__ActvGuildRegattaTask.tsv') if r.get('TaskType')=='440' and r.get('Parameter1')=='1002']
item=next(r for r in tsv('Item__Item.tsv') if r['ID']=='1002')
tasktype=next(r for r in tsv('TaskType__TaskType.tsv') if r['ID']=='440')
config={'diamond_task_configs':cfg,'Item1002':{k:item[k] for k in ['ID','Name','Type','IsCount']},'TaskType440':{k:v for k,v in tasktype.items() if k in ['ID','EnumName','RefreshCount']},'pretrace':{'1':'AFRESH, accepted task onward'},'not_player_actual_cfg':True}
save('config_summary.json',config)
messages=read('latest_aics_messages.json')['messages']
quotes=[]
for m in messages:
 if m.get('sender')=='PLAYER':quotes.append({'at_bjt':dt.datetime.fromtimestamp(m['createdAt']/1000,TZ).isoformat(),'createdAt_epoch_ms':m['createdAt'],'content':m.get('content'),'files':m.get('files')})
save('player_quotes.json',{'message_count':len(messages),'player_quotes':quotes,'attachment_count':sum(len(q['files'] or []) for q in quotes),'meaning':'不能完成任务且钻石被扣，并未明确说不能接取、未指明消耗钻石任务或显示0','reported_local_time_timezone_unknown':True})
assets=read('all_diamond_assets.json')['rows'];spent=[a for a in assets if a['change_type']=='2']
def group(rows):
 c=collections.Counter()
 for r in rows:c[r['reason_id']]+=r['change_count']
 return dict(c)
windows=[('entire_queried_window','2026-10-29','2026-11-03'),('after_earliest_accept_attempt_before_complaint','2026-10-30 16:50:27.343','2026-11-01 22:21:58.157'),('Nov1_before_first_buy','2026-11-01','2026-11-01 22:09:39.944'),('Nov1_just_before_buy_2151_through_complaint','2026-11-01 21:51:00','2026-11-01 22:21:58.157'),('first_buy_through_complaint','2026-11-01 22:09:39.944','2026-11-01 22:21:58.157'),('since_complaint','2026-11-01 22:21:58.157','2026-11-03')]
summary=[]
for n,b,e in windows:
 rows=[a for a in spent if b<=a['created_at_str']<e];summary.append({'window':n,'bjt_begin':b,'bjt_end_exclusive':e,'rows':len(rows),'spent_sum':sum(r['change_count'] for r in rows),'by_reason':group(rows),'does_not_establish_acceptance':True})
save('asset_summary.json',{'asset_rows':len(assets),'expense_rows':len(spent),'windows':summary,'all_expenses':spent,'warning':'无actual taskcfg/startTime/curprogress，不可把某时间窗总花费直接当任务有效进度；用途为买次数不排除它计入440钻石消费。'})
timeline=json.loads((R.parent/'request_timeline.json').read_text(encoding='utf-8'))
ops=[r for r in timeline if r['request'] in ['GuildRegattaTaskOpReq','GuildRegattaTaskRewardReq','GuildRegattaBuyChanceReq']]
save('task_request_chain_reused.json',{'source':str(R.parent/'request_timeline.json'),'earliest_accept_attempt':next((r for r in ops if r['request']=='GuildRegattaTaskOpReq' and r['payload'].get('op')==0),None),'op_counts':dict(collections.Counter(r['request'] for r in ops)),'giveup_requests':sum(r['request']=='GuildRegattaTaskOpReq' and r['payload'].get('op')==2 for r in ops),'requests':ops,'ack_is_not_implied_by_request':True})
target_attempts=[r for r in ops if r['request']=='GuildRegattaTaskOpReq' and all(r['payload'].get(k)==v for k,v in {'type':2,'slot':10,'questId':13,'op':0}.items())]
target_start='2026-11-01 22:05:17.458'
target_before=[a for a in spent if a['created_at_str'].startswith('2026-11-01') and a['created_at_str']<target_start]
target_after=[a for a in spent if target_start<=a['created_at_str']<'2026-11-01 22:21:58.157']
target_later=[a for a in spent if a['created_at_str']>='2026-11-01 22:21:58.157']
save('target_slot10_timing.json',{'target':{'type':2,'meaning':'union board, not TaskType440','slot':10,'questId':13,'op':0},'earliest_request_at_bjt_ms':'2026-11-01T22:05:17.458+08:00','original_timestamp_preserved':target_attempts[0]['at_bjt'],'attempts':target_attempts,'nov1_spent_before_first_target_request':sum(a['change_count'] for a in target_before),'two_2151_expenses': [a for a in target_before if a['created_at_str'].startswith('2026-11-01 21:51:')],'two_2151_total':6000,'two_2151_relation':'both BEFORE earliest target-slot request, not post-accept for this slot/quest','after_first_target_request_until_complaint':{'expenses':target_after,'sum':sum(a['change_count'] for a in target_after),'meaning':'600 is gross-consumption upper bound for this candidate task before complaint; Req does not prove acceptance and cfg unknown; not asserted actual progress'},'since_complaint':{'expenses':target_later,'sum':sum(a['change_count'] for a in target_later)},'all_since_first_target_request_to_watermark':{'sum':sum(a['change_count'] for a in target_after+target_later),'meaning':'610 gross upper bound through current warehouse window, not verified eligible progress'},'current_diamond_cfg_min_target':min(int(c['Count']) for c in cfg),'pretrace_1':True,'conditional_result':'If this slot was accepted successfully as a fresh 440/1002 task at/after22:05:17, at most600 post-request diamonds before complaint cannot complete current minimum5000 target. Earlier17713 incl21:51 6000 cannot be retroactively counted. This does not establish actual cfg, success, progress600, or that player reported a zero counter.'})
anchors={}
for filename,needles in {'ActivityMeta.GuildRegatta.cs':['private void RefreshGuildRegattaTaskListen','public void GuildRegattaSetTaskProgress','private void OnGuildRegattaBuyChanceReq'],'StorageMeta.cs':['public ErrorCode ReduceItem(int'],'ResMeta.cs':['public ErrorCode TryUseRes'],'TriggerMeta.cs':['public void TriggerUsedItem'],'TaskDataHandler.cs':['public void AddTriggerData<T>(OneParameterKey','private void FireTriggerDataChangeEvent<T>(OneParameterKey'],'ActivityGuildRegattaCondition.cs':['private void OnActivityTaskListUpdate','void ITaskDataProvider.SetTaskProgress'],'TaskManager.cs':['public void RefreshTasks','private ITaskUpdater CreateTaskUpdater'],'CommonTaskUpdater.cs':['private void InitProgress','private void ModifyTaskProgress','private void OnOneParameterDataChanged']}.items():
 lines=(R/'source'/filename).read_text(encoding='utf-8-sig').splitlines()
 anchors[filename]=[{'symbol':n,'line':next(i for i,l in enumerate(lines,1) if n in l)} for n in needles]
save('source_anchors.json',anchors)
print(json.dumps({'expense_windows':[{k:v for k,v in w.items() if k in ['window','rows','spent_sum']} for w in summary],'config_count':len(cfg),'TaskType440':config['TaskType440'],'op_counts':dict(collections.Counter(r['request'] for r in ops)),'player_quotes':len(quotes)},ensure_ascii=False))
