import pathlib,json,hashlib,datetime as dt
R=pathlib.Path(__file__).resolve().parent
entity='HEngine.Helper.ModuleHelper.GetModule<HEngine.EntityModule>().GetEntity<Play.ServerPlayer>({uid}L)?.GetMeta<Play.ActivityMeta>()?.GetActivityData(7701995844969693184L)?.guildRegattaData'
offline='await HEngine.Helper.ModuleHelper.GetModule<HEngine.DBSlaveModule>().FindRawAsync(MongoDB.Driver.Builders<MongoDB.Bson.BsonDocument>.Filter.Eq("_id",{uid}L),limit:1,projectionFields:new System.Collections.Generic.List<string>{{"activity.activityDict"}},colName:"ServerPlayer")'
items=[]
for case,server,uid,slot,quest in [('AI-44008',2660,2599280,15,6),('AI-43992',2280,2086290,10,13)]:
 items.append({'case':case,'serverId':server,'userId':uid,'activityId':'7701995844969693184','historical_request_only':{'type':2,'slot':slot,'questId':quest,'op':0,'is_not_success_Ack':True},'execution_target':'Existing PlayService of serverId '+str(server),'preferred_existing_memory_read':{'expression_candidate':entity.format(uid=uid),'side_effect_boundary':'Normal ActivityMeta Data getter may set framework dirty/cache flag, as permitted; no mutation of task/assets and no forced player load.','null_handling':'Null may mean entity not loaded or activity absent; do not infer player has no task.'},'supported_offline_read_fallback':{'expression_candidate':offline.format(uid=uid),'collection':'ServerPlayer','filter':{'_id':uid},'projection':['activity.activityDict'],'limit':1,'read_preference':'existing DBSlave SecondaryPreferred','side_effect_boundary':'Raw Mongo projection; does not register entity or trigger OnLoad/init/settlement.','freshness':'Persistent snapshot may lag online memory; label origin and snapshot/query time.'},'local_result_projection':['curTask (full: cfgId/type/slot/questId/progress/completed)','unionData.tasks['+str(slot)+'] (full slot record, includes cfg/quest/start/owner fields if present)','personalTasks (full; obtain active personal startTime if needed)','usedTimes','buyTimes','completedTasks','score']})
data={'purpose':'Reviewable two-player read package. Once user provides the existing official server-query entry, map its verified schema to these supported reads. No guessed HTTP endpoint, GM operation, arbitrary injected script, or approval bypass.','prepared_at':dt.datetime.now().astimezone().isoformat(),'network_contract':None,'status':'READY_FOR_OFFICIAL_ENTRY_CONTRACT_NOT_EXECUTED','source_contract':'../../../server_query/source_path/conclusion.json','requests':items,'execution_sequence':['Verify exact menu/URL and existing read request schema; do not assume these C# expression candidates are accepted everywhere.','Select each correct server PlayService and first use existing in-memory entity getter. Do not invoke GetPlayerAsync or LoadEntityAsync.','If no in-memory entity, use official offline activity-component export, or supported DBSlave raw projection if the official entry supports it.','Save raw returned document and timestamp/source first; select activityId locally without guessing long-key BSON layout.','Record actual cfg and map to fixed deployed config; compare accepted task start and valid period against existing real spend/draw events.','If contradiction proves a reachable defect, send root exact owner files and red example for independent fix/MR; otherwise record concrete mechanism.'], 'result_acceptance':['HTTP/submission success alone does not mean task read completed. Actual returned curTask and slot fields required.','Current progress14 for rose cannot be reported as proof that original02:54 zero was fixed.','Null/absent document cannot be interpreted as an empty task until server/entity/activity selection verified.','No actual task state has been obtained in this package; do not generate compensation or completion lists from it.']}
(R/'query_package.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
md='''# 两案当前任务只读查询包

用途：用户提供现成“服务器查询”菜单/URL后立即执行取证，不再重复枚举平台接口。查询包当前未执行；其中C#表达式是由现成生产源码核实的候选，必须先适配该入口真实支持的语法。

| 案件 | 服 | 玩家 | 活动实例 | 原请求槽/任务版本 |
|---|---:|---:|---|---|
| AI-44008玫瑰 |2660|2599280|7701995844969693184|公会slot15 / quest6|
| AI-43992钻石 |2280|2086290|7701995844969693184|公会slot10 / quest13|

每条在对应服PlayService执行，优先读取已加载实体：

'''
for x in items:
 md+='**'+x['case']+'**\n\n```csharp\n'+x['preferred_existing_memory_read']['expression_candidate']+'\n```\n\n'
md+='''无内存实体时，不强加载玩家。优先现成离线活动组件导出；若官方入口支持现有DBSlave读取，采用以下原始投影，只将UID换成查询包中另一玩家UID：

```csharp
'''+items[0]['supported_offline_read_fallback']['expression_candidate']+'''
```

保存完整返回原件、读取时间、对应服务器与内存/持久化来源。取出本期guildRegattaData后，只需curTask完整记录、对应公会槽位完整记录、personalTasks、usedTimes/buyTimes/completedTasks/score。整段activityDict用于避免猜长整型字典的BSON编码，选期在本地完成。持久化从库可滞后内存；null不等于玩家没有任务。

在线getter的框架dirty/cache标记按已授权口径允许；不调用GetPlayerAsync/LoadEntityAsync，不结算、初始化、修改或存盘业务值。未提交GM、未更改生产verbose开关。

本轮已完成：两案AICS/BI刷新；玫瑰仍26条、原14次，钻石仍16条、10:55后无新钻石消费，两人无新远航领奖。Loki原成功标签的一分钟阳性对照也60秒超时，因此缺的是通道读结果，不是把无结果当无操作。6份888ec34响应链快照已核哈希；Release生产默认不打印回包，若已有回包则UpdateActivityDatasNtf包含所需数据，TaskOpAck本身没有cfg/progress。

判定门槛：先取得真实cfg、接取/开始时间、有效任务和进度，再对照已有资产/事件。未取得前不制作真实补数表、不改800或440任务目标、不提交猜测性MR。
'''
(R/'查询包.md').write_text(md,encoding='utf-8')
files=['query_package.json','aics_latest.json','current_activity.json','date_events.json','rose_ticket_assets.json','watermarks.json','long_log_attempt.json','near_complaint.json','latest_requests.json','connection_control.json','response_source_manifest.json','response_path.json','historical_query_search.json','capability_handoff.json','diamond_refresh/aics.json','diamond_refresh/assets_incremental.json','diamond_refresh/task_activity.json','diamond_refresh/event_summary.json','diamond_refresh/watermarks.json','diamond_refresh/conclusion.json']
manifest=[{'file':p,'bytes':(R/p).stat().st_size,'sha256':hashlib.sha256((R/p).read_bytes()).hexdigest()} for p in files]
(R/'evidence_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
assert len(items)==2 and all('LoadEntityAsync' not in x['preferred_existing_memory_read']['expression_candidate'] and 'GetPlayerAsync' not in x['preferred_existing_memory_read']['expression_candidate'] for x in items)
assert all(hashlib.sha256((R/x['file']).read_bytes()).hexdigest()==x['sha256'] for x in manifest)
print('QUERY_PACKAGE_READY_NOT_EXECUTED',len(items),'players;',len(manifest),'artifacts hash verified')
