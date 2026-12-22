import pathlib,json,datetime as dt,hashlib,ast,urllib.parse
R=pathlib.Path(__file__).resolve().parent
def read(n):return json.loads((R/n).read_text(encoding='utf-8-sig'))
def save(n,d):(R/n).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
mongo=pathlib.Path.home()/'.agents/skills/test-env-prepare-x3/scripts/mongo_query.py'
tree=ast.parse(mongo.read_text(encoding='utf-8-sig'));host=None
for n in tree.body:
 if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MONGO_URI' for t in n.targets) and isinstance(n.value,ast.Constant):
  host=urllib.parse.urlsplit(n.value.value).hostname
history=read('historical_query_search.json');control=read('connection_control.json');sources=read('response_source_manifest.json')
assert control.get('status')=='timeout_60s' and all(hashlib.sha256((R/m['snapshot']).read_bytes()).hexdigest()==m['sha256'] for m in sources)
save('capability_handoff.json',{
 'verified_at':dt.datetime.now().astimezone().isoformat(),
 'actual_network_read':'AICS and BI work. Known-positive one-minute Loki query with prior actual host/module/server labels times out60s. No Ack/result obtained; no absence conclusion.',
 'response_source_ref':'888ec34f0f6d8d0eb9a42e67705430c504319b25',
 'response_path':'Success TaskOp→UpdateActivityDatasNtf.activities[].guildRegattaData; TaskOpAck only proves errCode and has no cfg/progress. Framework outgoing trace default off gold. No switch changed.',
 'experience_checked':{'Claude_memory':'reference_igame_gm_send and project_x3_wonder_schedule_mismatch explicitly say prod Mongo channel unknown, beta tested','KB_and_skill':'related method docs and existing administrative scripts; no known production entity query success found in searched scope','Claude_history_and_latest12_transcripts':{'files':len(history['coverage']),'matching_records':len(history['hits'])},'official_mongo_script':{'path':str(mongo),'host_without_credentials':host,'method':'query_player(server_id,player_id,fields)→ServerPlayer.find_one(_id,projection)','environment':'existing beta endpoint, not production; do not query prod IDs in this cluster or rewrite endpoint by guess'},'official_kadmin_script':'query_app only application/process info; no existing entity-data query exposed in inspected function'},
 'next_executable_step':'Root has requested exact existing server-query menu/URL from user. On arrival: verify read request schema then execute these two minimal reads; do not request new GM approval or insert arbitrary scripts.',
 'read_requests':[
  {'case':'AI-44008','serverId':2660,'userId':2599280,'activityId':'7701995844969693184','fields':['curTask','unionData.tasks[15]','personalTasks','usedTimes','buyTimes','completedTasks']},
  {'case':'AI-43992','serverId':2280,'userId':2086290,'activityId':'7701995844969693184','fields':['curTask','unionData.tasks[10]','personalTasks[0]','usedTimes','buyTimes','completedTasks']}
 ],
 'read_contract':'../../../server_query/source_path/conclusion.json; memory existing entity only; supported offline DBSlave FindRaw projection activity.activityDict with _id and limit1; record snapshot time and memory/persistence origin.',
 'fix_gate':'If actual cfg + successful accept/time + valid events conflict with real progress, isolate real reachable root cause and notify root owner files before independent fix/MR. No speculative counter/goal changes.'
})
D=R/'diamond_refresh'
def dr(n):return json.loads((D/n).read_text(encoding='utf-8'))
aics=dr('aics.json');assets=dr('assets_incremental.json');activity=dr('task_activity.json');events=dr('event_summary.json');wm=dr('watermarks.json')
assert len(aics['messages'])==16 and not assets['rows'] and not activity['rows']
save('diamond_refresh/conclusion.json',{'case':'AI-43992','userId':2086290,'serverId':2280,'verified_at':dt.datetime.now().astimezone().isoformat(),'classification':'玩家真实任务身份/进度仍未获取，不能确认BUG或非BUG；未制作推测性MR','fresh_facts':{'aics_messages':16,'new_Item1002_rows_since_BJT_10_55':0,'Nov2_task20_or_cfg109401_activity_rows':0,'events_since_BJT_10_55':events['rows'],'watermarks':wm['rows']},'meaning':'玩家至11:56/11:57仍有其他活动与资产更新，因此不是整名玩家数据都停更；当前没有新增钻石消费或远航领奖可补足任务身份。唯一新增事件为11:54:56 JoinRallyBattle。','prior_evidence_preserved':'既有精确slot10/quest13首次请求后至投诉消费600，与之前17713分开；请求不等于成功接取，当前实际cfg未知。','not_reused_as_new_verification':'未重复既有6个探针；本轮新验证是AICS/BI刷新、响应源码与已知阳性Loki通道诊断。','next':'按capability_handoff.json现成官方服务器查询取curTask与slot10；若任务确为440/1002，再按实际开始/有效期对账，不要求玩家花钻测试。'})
print('CAPABILITY HANDOFF saved; diamond16 messages, 0 new gems, 0 task records; sources hash verified')
