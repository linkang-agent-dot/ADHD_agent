import pathlib,json,datetime as dt,hashlib
R=pathlib.Path(__file__).resolve().parent;TZ=dt.timezone(dt.timedelta(hours=8))
def read(n):return json.loads((R/n).read_text(encoding='utf-8'))
def save(n,d):(R/n).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
aics=read('aics_latest.json');acts=read('current_activity.json');events=read('date_events.json');assets=read('rose_ticket_assets.json');wm=read('watermarks.json')
draws=[x for x in events['rows'] if x['created_at_str']>'2026-11-02 02:50:57.961']
consumed=[x for x in assets['rows'] if x['asset_id']=='Item_1022' and x['change_type']=='2']
tickets=[x for x in assets['rows'] if x['asset_id']=='Item_140033']
assert len(aics['messages'])==26 and len(acts['rows'])==1 and len(events['rows'])==8 and len(assets['rows'])==17
assert sum(json.loads(x['event_paramter'])['drawCardNum'] for x in draws)==14
assert sum(x['change_count'] for x in consumed)==14 and not tickets
assert json.loads(acts['rows'][0]['attribute1'])['taskCfgId']==9315001
logs=[]
for name in ['long_log_attempt.json','near_complaint.json','latest_requests.json']:
 p=R/name
 if p.exists():
  d=read(p.name);rows=d.get('rows');logs.append({'file':p.name,'from':d['from'],'to':d['to'],'queried_at':d.get('queried_at'),'status':d.get('status','completed'),'returncode':d.get('returncode'),'saturated':d.get('saturated'),'rows':None if rows is None else len(rows),'requests':rows})
 else:logs.append({'file':p.name,'status':'未取得查询结果，不能解释为0行'})
validation={'verified_at':dt.datetime.now(TZ).isoformat(),'AICS':{'queried_at':aics['queried_at'],'messages':26,'last_player_at_bjt':'2026-11-02T02:54:59.481+08:00','new_player_followup':False},'warehouse_watermarks':wm['rows'],'warehouse_query_times':{n:read(n+'.json')['queried_at'] for n in ['current_activity','date_events','rose_ticket_assets','watermarks']},'activity_rows':len(acts['rows']),'date_event_rows':len(events['rows']),'post_accept_request_draw_count':14,'rose_consumed':14,'ticket140033_rows':0,'log_queries':logs,'actual_curTask_retrieved':False,'actual_accept_Ack_retrieved':False}
save('validation.json',validation)
c={'goal':'取得AI44008玩家真实任务身份和当前进度，判断是否需要修复/补数；本轮只读刷新后续证据，不重复受控探针。','case':'AI-44008','uid':2599280,'server':2660,'classification':'高优先级待证，不能认定原0进度是BUG或正常，也不足以批准补数','actual_task_cfg':None,'actual_current_progress':None,'new_evidence':[
 '12:16左右重新读取AICS仍26条，最新玩家话仍02:54:59，无新图或后续完成回报。',
 '活动水位推进至11:59:25.293、资产至11:59:56.861，玩家仍仅02:50:46旧个人任务9315001领奖，无新领奖暴露实际cfg。',
 '本日1022只有原14次约会扣除；140033无变化行。日期事件水位10:59:59.639，玩家仍只有接取请求前3次免费及请求后14次pool711。'
 ],'log_refresh':logs,'boundary':[
 '未从后续记录拿到成功接取Ack、curTask或公会slot15/quest6实际cfg。无新领奖不等于没有任务，也不等于进度仍为0。',
 '14不足15只能解释未完成，不能解释已接800任务的0进度。真实任务也可能是同游票440，不能仅凭玩家俄语或图像断定800。',
 '现成官方服务器查询外部入口尚未定位；已有代码侧受支持读取链不等于已经执行。未重提6994、未审批、未猜接口或生产eval。',
 '既有受控真实方法计数和生产正对照仅证明链路可通，不能替代这个玩家状态。'
 ],'minimal_decisive_evidence':{'kind':'官方服务器查询/活动组件现成只读导出','activityId':'7701995844969693184','projection':['curTask.cfgId','curTask.type','curTask.slot','curTask.questId','curTask.progress','curTask.completed','unionData.tasks[15]'],'source_contract':'../../../server_query/source_path/conclusion.json','memory_read':'仅取已在内存的ServerPlayer→ActivityMeta.GetActivityData(activityId).guildRegattaData；无实体时不强加载','offline_read':'现成DBSlave.FindRawAsync，ServerPlayer _id2599280，limit1，projection activity.activityDict；返回持久化快照时间，可能滞后内存','outcome_rules':['cfg800且真实接取成功、progress0并对应14次触发，才可推进计数监听失败；需保存接受时间与监听状态以定位红例。','cfg440+140033且未耗票，0进度可由任务语义解释。','当前progress14则当前计数正常，仍不能据此声称原02:54的0已修。']},'mutations':'仅新增rose_followup_1102取证脚本、SQL和JSON/MD；无业务、配置、生产、Jira或客服消息改动'}
save('conclusion.json',c)
(R/'结论.md').write_text('''# AI-44008 玫瑰任务后续核查

结论：仍是高优先级待证；这轮没有取得玩家真实任务配置与当前进度，不能认定原0进度是BUG或正常，也不足以决定补数。

本轮新增的是更新后的排查覆盖：AICS仍26条、玩家最后话仍02:54:59；活动/资产水位已到11:59，仍只有旧个人任务9315001领奖。1022无原14次以外新消耗，140033无记录；日期事件仍是接取请求前3次免费、请求后14次pool711。后续日志的实际完成状态与记录见validation.json，未完成查询不得当作无请求。

14不足15不能解释0。缺的决定性事实仍是本玩家curTask的cfgId/type/slot/questId/progress/completed及公会slot15/quest6，而非再测一遍通用计数。现成代码读取链已经核实，但外部服务器查询入口未获知；没有猜接口、绕审批、新GM或临时生产脚本。

下一步只需从官方服务器查询或现成活动组件导出取得上述字段及快照时间。800且成功接取后14次仍0，才进一步定位个人监听失败；440同游票且无耗票则有正常语义解释；当前14仅证明当前正常，不能消除原0反馈。详见conclusion.json的最小字段投影与判定分支。
''',encoding='utf-8')
print('VERIFIED',len(aics['messages']),'messages;',len(acts['rows']),'activity;',len(events['rows']),'date events;',len(assets['rows']),'assets;',sum(1 for x in logs if x.get('returncode')==0 and x.get('rows') is not None),'completed log windows')

