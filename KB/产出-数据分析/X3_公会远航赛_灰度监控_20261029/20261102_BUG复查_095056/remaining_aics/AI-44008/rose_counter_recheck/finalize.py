import pathlib,json,hashlib,datetime as dt,csv,re
R=pathlib.Path(__file__).resolve().parent
def read(n):return json.loads((R/n).read_text(encoding='utf-8-sig'))
manifest=read('source_manifest.json');ref='4cdbb11f1114365b904bd557a05d15209e4e597b'
extra={
 'PlayerActivityTriggerConditionBase.cs':'client/Assets/Scripts/CSSharedHotfix/Game/Activity/ActivityTriggerConditions/PlayerActivityTriggerConditionBase.cs',
 'EventTaskMeta.cs':'server/GameServer/Entity/Player/EventTaskMeta.cs',
 'UnionActivityMeta.GuildRegatta.cs':'server/GameServer.Hotfix/UnionMeta/Activity/UnionActivityMeta.GuildRegatta.cs',
 'UIHelper.Task.cs':'client/Assets/Scripts/UI/Tools/UIHelper.Task.cs'}
for file,path in extra.items():
 p=R/'source'/'new_master'/file
 manifest.append({'label':'new_master','ref':ref,'path':path,'file':str(p.relative_to(R)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
# Idempotent manifest, preserving only unique source/ref snapshots.
manifest=list({(x['label'],x['path']):x for x in manifest}.values())
(R/'source_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert all(hashlib.sha256((R/x['file']).read_bytes()).hexdigest()==x['sha256'] for x in manifest)
group={}
for x in manifest:
 if x['path'] not in extra.values():group.setdefault(x['path'],{})[x['label']]=x['sha256']
assert len(group)==9 and all(len(set(v.values()))==1 for v in group.values())
samples=read('positive_samples.json')['rows'];assert len(samples)==1
sample=samples[0];payload=json.loads(sample['attribute1']);assert sample['user_id']=='2595913' and payload['taskCfgId']==9312572 and payload['unionId']==7670052056451776515
events=read('positive_date_events.json')['rows'];after=[x for x in events if '2026-10-31 16:19:43.247'<=x['created_at_str']<='2026-10-31 16:41:41.576000000000']
params=[json.loads(x['event_paramter']) for x in after];assert len(after)==5 and sum(x['drawCardNum'] for x in params)==50 and all(x['dateDrawCardID']==710 for x in params)
requests=read('positive_requests.json');assert requests['returncode']==0 and len(requests['rows'])==26 and not requests['saturated']
same_slot=[{'at':x['timestamp'],'request':x['line'].strip()} for x in requests['rows'] if '"slot":15,"questId":6' in x['line']]
assert len(same_slot)==2 and not any('TaskRewardReq' in x['request'] for x in same_slot)
aics=read('aics_latest.json');assert len(aics['messages'])==26
watermarks=read('watermarks.json');assert len(watermarks['rows'])==2 and all(x['latest'] for x in watermarks['rows'])
c=read('task_candidates.json');assert c['task_count']==358 and not c['all_item1022_tasks']
assert not any(x['Parameter1']!='140033' for x in c['type440_rose_matches'])
locales=read('locale_semantics.json');
def ru(key):
 vals={x['ru'] for x in locales['rows'] if key in x['keys'].split('|')};assert len(vals)==1;return next(iter(vals))
render800=ru('TXT_TaskType_EventTxt2_800').format(15)
render440=ru('TXT_TaskType_EventTxt2_440').format(15,ru('TXT_Item_Name_140033'))
reloads={n:read(n+'.json') for n in ['prod_reload_nov1','prod_reload_precomplaint_nov2']}
assert all(x['returncode']==0 and not x['saturated'] and len(x['rows'])==0 for x in reloads.values())
result={
 'goal':'复核AI44008实际任务候选、俄语语义、约会新旧监听及版本，补生产正对照；不把master正确直接当原玩家非BUG。',
 'verified_at':dt.datetime.now().astimezone().isoformat(),
 'verdict':'原玩家案仍为待证BUG。新增证据排除了近几日master才补计数hook的解释，并证明同公会某800任务线上可通；未证原玩家接取成功或真实cfg，也未找到可达确定缺陷。',
 'new_findings':{
  'all_task_enumeration':{'count':358,'type440_or_other_parameter1022_tasks':0,'type440_romantic_rose1037_or_other_rose_tasks':0,
    'fifteen_date_count_candidates':['9311071','9312571'],'fifteen_ticket_candidates':['9311123','9312623'],'candidate_boundary':'800与440同游票均是可见15任务，俄语玩家的转述不能取代实际cfg。'},
  'official_russian_text':{'800_rendered_count15':render800,'440_item140033_rendered_count15':render440,'1022_name':ru('TXT_Item_Name_1022'),'1037_name':ru('TXT_Item_Name_1037'),
    'player_quote':'принял задание потратить 15 роз на свидание','assessment':'原话说花15玫瑰约会，更接近玫瑰约会操作的自然转述；不是800正式文本逐字复述。正式同游票文本明确Билет на свидание，无玫瑰物名。仅文本相近度不能定任务，更没有玫瑰界面截图。','source':'locale_semantics.json，固定Text TSV实际ru列，无手写翻译；row为CSV逻辑记录序号。'},
  'versions':{'refs':{'new':ref,'prior':'b5630381ff322b0de5f61095bae9b30e3ef39206','oct30_base':'8fdb7e6b6b3ed6065afb288acf86308e2379e3d3'},'nine_critical_files_identical':True,'file_hashes':group,
    'hook_introduced':'53aa6f979187f82a72f62e3794ea8fb21322ddac on 2024-09-19 16:11:02+08:00',
    'hook_history':'reachable new master history -G TriggerDateDrawTimes returned only the 2024 introduction for DateMemoryMeta; not a recent November hook addition.',
    'production_reload_query':'2660服11/1全天及11/2 00:00–02:55无Reload Start/Finished/rejected/error/canceled匹配。仅表示这些明确窗口未见热更记录，不证明没部署/重启，也不将scriptMd5反推出完整commit。',
    'runtime_boundary':'b563、新4cdbb11及10/30基座的相关方法/配置无差异，排除这三份源之间的逻辑差。实际故障进程的内存监听/完整程序集仍未直接读取。'},
  'positive_production_control':{'server':'2660','user':'2595913','guild':'7670052056451776515','accepted_request_bjt':'2026-10-31 16:19:43.247','task_type':2,'slot':12,'questId':4,'actual_reward_cfg':9312572,'cfg_count':50,'date_pool':710,'memory':1005,'draws':after,'draw_count':50,'rose_consume':50,'reward':sample,
    'meaning':'同服同公会的DateMemoryDateReq(5次times10)及独立DateDrawCard=50与成功800任务领奖连成正对照；证明某800线上链可计数。',
    'does_not_prove':'不是原玩家，不是15次9312571，也不是pool711；不能排除原玩家监听缺失/接取失败/不同实际cfg。'},
  'same_slot_history':{'requests':same_slot,'reward_same_slot_in_observed_control_window':False,'boundary':'仅看到2595913于16:42:03请求接slot15/quest6、16:42:51请求放弃，没有同槽领奖或cfg；不推出该任务内容、不称操作成功。'},
  'latest_aics':{'queried_at':aics['queried_at'],'message_count':26,'new_rose_screenshot':False,'last_player_bjt':'2026-11-02 02:54:59.481+08:00'}
 },
 'fresh_source_watermarks':watermarks,
 'event_and_lifecycle_review':[
  '旧/新约会池710/711都经DateMemoryDateReq→同一TryDate。成功末尾无pool分支，统一TriggerDateDrawTimes(times)，再发DateDrawCard。不是按pool各挂一条监听。',
  'TriggerMeta.Handler实际为GetMeta<EventTaskMeta>().Handler；ActivityTriggerConditionBase.EventTriggerDataProvider也取EventTaskMeta，故生产源码发送与监听同一TaskDataHandler。任务800的Parameter1/2均空，不按pool/memoryId筛。',
  'ActivityMeta.InitTriggerConditions先Destroy旧condition、Clear，再Init注册OnActivityTaskListUpdate，最后Start；远航OnStart→GuildRegattaInit→RefreshTaskListen重建当前任务。AFRESH初始化0保护不覆已有进度。',
  '公会接取需要联盟成功Ack后才设置curTask及刷新监听，之后推玩家活动数据，最后Defer回客户端Ack。仅AcceptReq不能证明监听已经开始。',
  '接受到接取成功之前发生的动作按AFRESH不追溯，这是机制边界；原案首次抽在Req后约56.7秒，没有成功Ack，不把这个顺序候选硬判本案根因。',
  '候选15次约会及15票公会任务LimitMinutes=480；若本次成功新接，约2分钟后不应因自身8小时时限到期，但仍缺真实cfg/当前槽归属。',
  '本轮没有找到可证可达的0进度缺陷，不新增任意注入错误状态的红例；上一轮15项真实方法探针只证明受控正常链路。'
 ],
 'minimal_missing_evidence':'原玩家的真实curTask（cfgId/type/slot/questId/progress/completed）及slot15/quest6实际配置/归属，最好故障时下发；没有它无法在800计数缺失、440票任务不匹配、未接取成功或选格不匹配之间定案。',
 'next_step':'保留原案待证，继续用户指定服务器查询通道取得既有状态；本轮不重提/审批6994、不猜接口、不生产eval、不让玩家追加消费。',
 'changes':'仅新增rose_counter_recheck目录的配置/源码快照、SQL/Loki/语言证据及结论，未改代码/配置/生产/Jira或发送外部消息。',
 'validation':{'status':'PASS for 31 source hashes, 358-task enumeration, exact RU source terms, 50-draw positive-control arithmetic, unsaturated logs; original defect unconfirmed','positive_requests_rows':26,'source_snapshots':len(manifest),'no_new_probe_claimed':True}
}
(R/'conclusion.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(R/'玫瑰重查结论.md').write_text(f'''# AI-44008玫瑰进度0：语义、版本与生产正对照

受众最关心：这次新增证据能排掉哪些原因，原玩家是否已经可判BUG。

**仍待证，未找到确定功能缺陷；本轮新增了生产正对照和版本排查证据。**

全358条远航任务中，没有以1022永生玫瑰或1037浪漫玫瑰为参数的消耗任务。15次约会候选是800的9311071/9312571；另有440的15张同游票140033任务9311123/9312623。实际cfg仍未知。

固定Text TSV俄语：800显示“{render800}”，票任务显示“{render440}”；1022叫“{ru('TXT_Item_Name_1022')}”，140033叫“{ru('TXT_Item_Name_140033')}”。玩家说“花15玫瑰约会”，不是正式800文本逐字复述，也没有玫瑰任务截图，不能据此定cfg。

同服、同公会玩家2595913在10月31日16:19接slot12/quest4，16:40用pool710/memory1005连发5次十连；数仓独立记录50抽、消耗50，16:41成功领取9312572（800/50次）304分。它证明该公会**某800线上链能通**，不等于原玩家15次/pool711任务正常。此人随后仅请求接取和放弃slot15/quest6，没有同槽领奖或实际cfg，不能再推。

新master4cdbb11、原b563和10月30日基座8fdb的9个关键配置/源码文件逐字相同；抽卡计数hook在2024年9月19日已引入，排除“这两天master才补hook”的解释。2660服11月1日全天及11月2日00:00–02:55未检到热更记录，但不据此反推实际完整发布版本。

pool710/711通过同一TryDate及无pool参数的800事件。发送和远航监听实际都走EventTaskMeta.Handler。接取成功Ack后才设curTask、挂监听；初始化/热更重建的静态链路未发现确定遗漏。没有构造任意错误状态来充当新红例。

最新AICS仍26条，无玫瑰图或新完成回报。本轮重读的2660数仓水位：事件10:59:59、活动10:59:34，覆盖投诉窗口，不据此推断玩家当前仍为0。最小缺证仍是原玩家真实curTask与公会slot15/quest6配置/归属；14不足15只能解释未完成，不能解释0。继续用户指定的服务器查询通道，不重提/审批GM、不生产eval、不让玩家再花玫瑰。

所有新材料在本目录，未改游戏/配置/生产/Jira，未外发。完整依据及边界见conclusion.json。
''',encoding='utf-8')
print(json.dumps({'source_snapshots':len(manifest),'positive_draws':50,'russian800':render800,'russianTicket':render440,'verdict':result['verdict']},ensure_ascii=False))
