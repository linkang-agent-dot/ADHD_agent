import sys,json,pathlib,datetime as dt,hashlib,subprocess
sys.dont_write_bytecode=True;sys.stdout.reconfigure(encoding='utf-8')
root=pathlib.Path(r'D:\CodexEvidence\X3_Regatta\20261102_BUG复查_095056\rose_case')
def read(n):return json.loads((root/(n+'.json')).read_text(encoding='utf-8-sig'))
def save(n,v):(root/n).write_text(json.dumps(v,ensure_ascii=False,indent=2,default=str)+'\n',encoding='utf-8')
activity=read('player_regatta_activity')['rows'];assets=read('player_target_assets')['rows'];events=read('player_date_events')['rows'];reqs=read('nov2_focused_requests')['rows']
reward=[r for r in activity if r['activity_type']=='20' and json.loads(r['attribute1']).get('activityCfgID')==109401]
draws=[{'at_bjt':r['created_at'],**json.loads(r['event_paramter'])} for r in events if r['event_name']=='DateDrawCard' and r['created_at']>='2026-11-02 02:50:57.961']
rose=[{k:r[k] for k in ['created_at','asset_id','change_count','balance','reason_id']} for r in assets if r['asset_id']=='Item_1022' and r['change_type']=='2' and r['created_at']>='2026-11-02 02:50:57.961']
pre=[{'at_bjt':r['created_at'],**json.loads(r['event_paramter'])} for r in events if r['event_name']=='DateDrawCard' and '2026-11-02 00:00'<=r['created_at']<'2026-11-02 02:50:57.961']
assert len(reward)==1 and len(draws)==5 and sum(x['drawCardNum'] for x in draws)==14 and sum(x['consume'] for x in draws)==14 and sum(x['change_count'] for x in rose)==14
assert len(pre)==3 and sum(x['drawCardNum'] for x in pre)==3 and all(x['consume']==0 for x in pre)
assert len(reqs)<1000 and not read('nov2_focused_requests')['saturated'] and not read('accept_draw_context')['saturated']
assert all(r['server_id']=='2660' for r in assets+events+activity)
summary={'accept_request_bjt':'2026-11-02T02:50:57.961+08:00','accept_request':{'type':2,'slot':15,'questId':6,'op':0,'activityId':'7701995844969693184','success_ack_obtained':False},'old_task_reward':[{k:r[k] for k in ['created_at','activity_id','activity_type','attribute1']} for r in reward],'post_request_draws':draws,'post_request_draw_count':14,'post_request_rose_cost':14,'rose_balance_before':89,'rose_balance_after':75,'pre_request_free_draws':pre,'post_request_rose_asset_rows':rose,'query_coverage':{'app_requests':len(reqs),'app_context':len(read('accept_draw_context')['rows']),'assets':len(assets),'date_events':len(events),'task_rows_all_types':len(read('player_task20')['rows']),'task_rows_type20':sum(r['task_type']==20 for r in read('player_task20')['rows'])},'watermarks':read('watermarks')['rows']}
save('verified_summary.json',summary)
ref=read('source_manifest')[0]['ref']
extra={'TriggerMeta.cs':'server/GameServer.Hotfix/PlayerMeta/TriggerMeta.cs','BuiltinConditionHandlers.cs':'server/GameServer.Hotfix/Condition/Handlers/BuiltinConditionHandlers.cs','TaskDataHandler.cs':'client/Assets/Scripts/CSShared/Game/Task/TaskDataHandler.cs','ActivityGuildRegattaCondition.cs':'client/Assets/Scripts/CSSharedHotfix/Game/Activity/ActivityTriggerConditions/ActivityGuildRegattaCondition.cs','CActvGuildRegattaTaskEx.cs':'client/Assets/Scripts/CSShared/Game/CfgExtension/CActvGuildRegattaTaskEx.cs','EventTaskMeta.cs':'server/GameServer/Entity/Player/EventTaskMeta.cs','TaskManager.cs':'client/Assets/Scripts/CSShared/Game/Task/TaskManager.cs','CommonTaskUpdater.cs':'client/Assets/Scripts/CSShared/Game/Task/CommonTaskUpdater.cs'}
manifest=read('source_manifest')
for n,p in extra.items():manifest.append({'ref':ref,'path':p,'snapshot':str(root/'source'/n),'sha256':hashlib.sha256((root/'source'/n).read_bytes()).hexdigest()})
save('source_manifest.json',manifest)
conclusion={
 'goal':'只读取证确认2599280/2660远航赛新反馈“15玫瑰约会计数0”的实际行为、已证状态与最小下一步，不修改生产、代码、配置或Jira。',
 'phase':'read_only_investigation_complete_pending_runtime_state',
 'diagnosis':{'verdict':'UNCONFIRMED','summary':'旧任务占位已有成功领奖的独立证据；新案实际发生14次付费约会抽卡，但尚未拿到本次公会任务cfgId、curTask.progress/completed与接取成功回包，不能确认或排除0进度BUG。','old_issue':'2026-11-02 02:50:46.954北京时间任务9315001成功领奖type20，63分；证明当时合法领奖链路已走通并释放旧curTask，不证明旧问题代码被修复。','new_issue':'玩家02:54:59.481声称15玫瑰后显示0；独立数据仅证02:50:57.961接取公会slot15/quest6请求后14次DateDrawCard及14个Item_1022消耗。14不足15只能解释未完成，不能解释进度为何为0。','not_wad':'不判非BUG；不将实际次数差异当作0进度的完整解释；不套3952的同名道具误认结论。'},
 'confirmed_facts':[
  {'fact':'26条AICS按createdAt epoch精确转换；最新玩家新反馈为2026-11-02 02:54:59.481+08:00（UTC 11月1日18:54:59.481），2附件属于此前黑市周常反馈。','evidence':['aics_timeline.json','../AICS-6ae76dd1f46a0266109d5006_messages.json']},
  {'fact':'原个人任务9315001(建筑加速250分钟)在02:50:46.954成功领奖，taskType1/slot0/baseScore60/finalScore63；不能再仅凭Nov1上午0type20说持续无法参与。','evidence':['player_regatta_activity.json','nov2_focused_requests.json']},
  {'fact':'02:50:57.961发出本期activityId7701995844969693184公会任务接取请求type2/slot15/quest6/op0；日志未带cfgId且未取得成功Ack。','evidence':['nov2_focused_requests.json','accept_draw_context.json']},
  {'fact':'本轮抽卡在DateDrawCard池711/回忆1019，ten-draw10次+single4次=14次，consume14；资产1022永生玫瑰89降75，reason=date_memory_date。不是赠礼或同游消耗。','evidence':['player_date_events.json','player_target_assets.json','nov2_focused_requests.json','verified_summary.json']},
  {'fact':'当天00:45:39/42/45另有pool712/711/710各1次免费抽卡，在新接取请求之前，不能拼进新任务。','evidence':['player_date_events.json','verified_summary.json']},
  {'fact':'本轮无Item140033消耗；Item1020是本轮约会产出纪念票，01:06另有回忆升级消耗400，不能与新14朵玫瑰混作同一行为。','evidence':['player_target_assets.json','source/Item__Item.tsv']},
  {'fact':'固定origin/master ref b5630381ff322b0de5f61095bae9b30e3ef39206配置TaskType800为累计约会抽卡，15次候选为9311071(个人池9311)/9312571(公会池9312)，并非泛道具消耗type70；真实cfgId仍待状态快照。','evidence':['source/ActvGuildRegatta__ActvGuildRegattaTask.tsv:62','source/ActvGuildRegatta__ActvGuildRegattaTask.tsv:244','source/TaskType__TaskType.tsv:151','source_manifest.json']},
  {'fact':'同ref约会TryDate成功后TriggerDateDrawTimes(times)和DateDrawCard相邻；TriggerMeta向EventTaskType.DateCardDrawCount派发次数；远航条件按当前cfg挂TaskManager并写curTask.progress，不存在已确认的遗漏触发结论。','evidence':['source/DateMemoryMeta.cs:373','source/TriggerMeta.cs:903','source/ActivityGuildRegattaCondition.cs:60','source/ActivityGuildRegattaCondition.cs:116','source/ActivityMeta.GuildRegatta.cs:270']},
  {'fact':'数仓2660活动/事件/资产水位均到11月2日08:59，覆盖02:50~02:55投诉窗口；查询非API条数上限，日志21/90均未饱和。ods_user_task所查620行无task_type20，不代表远航curTask不存在。','evidence':['watermarks.json','verified_summary.json','player_task20.json']}
 ],
 '未核':['02:50:57公会任务接取是否成功，以及当时/当前curTask.cfgId、type/slot/questId、progress、completed。','公会slot15/quest6实际cfgId是否9312571；不能用15朵原话替代真实任务快照。','玩家看到0的具体界面、客户端下发数据与服务器curTask.progress是否一致。','生产当前实际加载版本、任务监听/baseline与TaskManager状态；master源码快照不等于生产运行时证据。','没有失败复现用例或服务器存档证实，本次不作根因定案。'],
 'plan':['优先通过获准的现有只读诊断/存档渠道获取activityId7701995844969693184玩家guildRegattaData：curTask完整字段、personalTasks、unionTasks(slot15/quest6)、usedTimes/completedTasks/score及对应客户端下发；不执行GM改值/清任务/领奖。','若实际cfg为800且服务端progress14，追客户端任务卡绑定/回包合并/显示0，最小修复应落显示或数据同步；验收14/15显示14且未完成。','若实际cfg为800且服务端progress0，检查接取成功后的RefreshGuildRegattaTaskListen→TaskManager→TaskDataHandler日期次数触发、初始化基线/热更重建，再用测试服固定状态复现10+4=14/15；确认断点后修复该接线或状态恢复。','若真实cfg/接取状态不同，重新按真实任务口径判断；不能擅改策划计数要求，不能让玩家额外花玫瑰验证。','测试服回归同时覆盖接取前免费抽不追溯、接取后免费抽按times计、10连抽按10计、14/15不完成、再1次15/15完成、领奖一次释放。'],
 'next_step':'root将本结论并入旧3953与新AICS后续跟进；下一项只读获取真实任务状态，或授权测试服按已证14抽链路复现。不要要求玩家再花玫瑰试错。',
 'minimal_fix_direction':'尚不提具体代码补丁。先用curTask.progress区分服务器计数与客户端显示，再只修已证失败环节；14不足15不可作为0计数的根因。',
 'actual_changes':{'game_code':'none','configuration':'none','production':'none','jira':'none','outbound_messages':'none','evidence_only':str(root)},
 'validation':{'result':'PASS for evidence calculations and query integrity; runtime defect unresolved','checks':['14 DateDrawCard次数=14 consume=14 Item1022扣减，89-75=14','接取前3次免费抽不计入本轮','本期成功领奖唯一1条，任务9315001','日志21/90条未饱和，数仓查询低于50000 API上限','所有新原始证据及源码快照只写D盘rose_case，未做构建或worktree']},
 'evidence_files':[{ 'file':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(root.glob('*.json')) if p.name!='conclusion.json']
}
save('conclusion.json',conclusion)
assert read('conclusion')['diagnosis']['verdict']=='UNCONFIRMED'
print(json.dumps({'conclusion':str(root/'conclusion.json'),'verified_draws':14,'verified_rose_cost':14,'old_task_reward_bjt':reward[0]['created_at'],'raw_messages':len(read('aics_timeline')),'validation':'PASS'},ensure_ascii=False))
