import sys
sys.dont_write_bytecode=True
import pathlib,json,datetime as dt,hashlib
R=pathlib.Path(__file__).parent
def read(n):return json.loads((R/n).read_text(encoding='utf-8-sig'))
v=read('validation.json');p=read('probe_results.json');timing=read('target_slot10_timing.json');cfg=read('config_summary.json')
assert v['exit_code']==0 and len(p['scenarios'])==6
assert p['scenarios'][0]['progressAfterEach']==[100,300,600]
assert timing['after_first_target_request_until_complaint']['sum']==600
result={
'case':'AI-43992','ticketId':'6ae748e8f46a0266109d208e','player':{'userId':2086290,'serverId':2280},
'checked_at':dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).isoformat(),
'phase':'counter_chain_verified_player_task_unconfirmed',
'diagnosis':{'classification':'UNCONFIRMED_PLAYER_BUG','direct_answer':'当前不能确认此玩家有钻石计数BUG。当前固定master的真实消费计数方法正常：已接440/1002后买次数三笔应累计600。原案没有实际任务cfg/进度或计数0的原话/截图。','retracted_assumption':'原话是无法完成且钻已扣，未明确无法接取。买次数用途不能用作排除440钻石消费计数的理由。','specific_normal_condition':'若22:05:17新接的确是440/1002，该Req之后至投诉仅消费600；PreTrace1不追溯之前的17713，600不足当前配置最小5000目标。此条件说明可能正常未完成，不能据此把本案判为非BUG。'},
'confirmed_facts':[
'新鲜AICS回拉16条，玩家3句俄文，无附件；未新增任务名、目标数、进度数或截图。',
'三笔100/200/300为guild_regatta买次数，但同样属于Item1002消费；当前源码未按此reason排除440。',
'当前固定master Item1002.Type=1、IsCount=1；guild_regatta不属于isGmReason的三个排除原因。',
'当前440/1002任务8项，Count分别5000/15000或6500/20000，PreTrace全部1；Score110/250是奖励积分，不是消费目标。',
'买次数真实方法在ReduceItem成功后递增buyTimes；ReduceItem走TryUseRes默认triggerTask=true；TriggerUsedItem投递440并同步回调当前任务；正常已接任务应100→300→600。',
'TaskManager只监听curTask且未完成的cfg；AFRESH不追溯接前消费，完成后停止监听；真实EventContainer支持回调中取消监听。',
'本轮查询全用途Item1002资产206条，其中消费97条；最新task20为0，资产水位11/2 10:57:23.257、活动水位10:56:13.239。task20为领奖完成，不能当接取。'],
'precise_target_timing':timing,
'latest_player_quotes':read('player_quotes.json'),
'asset_summary_file':'asset_summary.json',
'request_chain':{'file':'task_request_chain_reused.json','accept_attempts':23,'buy_requests':3,'reward_requests':0,'giveup_requests':0,'limitation':'这些是Req日志，未把空Ack当成功；无法从type2/slot10/quest13反推出TaskType440或实际cfg。'},
'code_path':['OnGuildRegattaBuyChanceReq','StorageMeta.ReduceItem(ResID.GEM,price,guild_regatta)','ResMeta.TryUseRes(...,triggerTask=true)','TriggerMeta.TriggerUsedItem: !isGmReason && CItem.IsCount','TaskDataHandler.AddTriggerData(EventTaskType.ItemUsedTypeTotalCount,1002,num)','TaskDataHandler.FireTriggerDataChangeEvent','CommonTaskUpdater.OnOneParameterDataChanged(Parameter1==1002)','CommonTaskUpdater.ModifyTaskProgress: delta accumulation and Count cap','ITaskDataProvider.SetTaskProgress','ActivityMeta.GuildRegattaSetTaskProgress: cur.progress/completed and client update'],
'source':{'fixed_ref':p['fixedRef'],'kind':'origin/master snapshot, not asserted deployed production','manifest':'source_manifest_probe.json','anchors':'source_anchors.json','config':'config_summary.json'},
'fresh_probe':{'validation':v,'results':p,'real_methods':'extract exact method bodies with Roslyn; complete real TaskManager, CommonTaskUpdater, EventContainer; no production code edits','test_fixtures':'in-memory resource/EventData/Smart collections, configuration records matching pinned TSV, network/gate/logger infrastructure; no live DB/production/Unity execution','not_covered':'deployed production binary equivalence, actual historical task state, real player screenshot/client DLC assemblies, full task-expiry lifecycle'},
'unverified':[
'玩家当时是否实际接到440/1002，具体cfgID/Count/PreTrace；22:05:17目标Req是否成功。',
'玩家当时curTask.progress/completed与所属板槽task.startTime及questId；没有实际0进度证据。',
'旧10/30个人slot0是否仍占用、是否已完成未领奖；既有候选探针不能替代玩家状态。',
'生产当时部署的代码/配置与当前固定master是否一致。',
'6995未执行，无当前线上curTask快照；本轮未审批、重复GM或猜服务器查询接口。'],
'plan':[
'通过用户提供的现成服务器查询入口，纯读activityId7701995844969693184对应的guildRegattaData.curTask(type/slot/questId/cfgId/progress/completed)、对应板槽cfgId/questId/startTime、personalTasks[0]及buyTimes。',
'将具体cfg解析到实际部署配置，按成功接取时点与有效期限过滤本目录全用途Item1002流水。',
'若证实有效已接440/1002且后续正常扣1002仍不增长，才判计数异常并对生产版本在测试环境复现；若增长600但Count5000，则是正常未完成。若任务不属440/1002，则单独解释实际任务条件。'],
'next_step':'先取真实任务身份与进度，使用已完成的真实方法探针与精准后消费上限作对照；不要求玩家额外花钻试错，不无条件清槽/退款。',
'actual_changes':{'new_local_evidence_only':str(R),'game_code':False,'game_config':False,'production_business_data':False,'jira':False,'outbound_messages':0,'new_gm_operations':0,'approvals':0,'prior_evidence_overwritten':False},
}
critical=['latest_aics_messages.json','player_quotes.json','all_diamond_assets.json','asset_summary.json','latest_task20.json','watermarks.json','target_slot10_timing.json','task_request_chain_reused.json','config_summary.json','source_manifest_probe.json','source_anchors.json','probe_results.json','validation.json','Program.cs','prepare_probe.py','fixture.cs.txt','counter_fixture.cs.txt','extracted_server_fixture.cs.txt','extracted_counter_fixture.cs.txt','probe_run_eventcontainer.log']
result['evidence_files']=[{'file':n,'sha256':hashlib.sha256((R/n).read_bytes()).hexdigest()} for n in critical]
(R/'conclusion.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(R/'findings.md').write_text('''# AI-43992 钻石消费计数复核

受众重要关心的是：玩家是否真的遇到计数BUG，以及600钻应不应该计入任务。

**当前尚不能把玩家案判成BUG或非BUG；当前固定master的真实计数链验证正常。** 买次数的100+200+300钻，在已经接取440/1002任务后，应累计到600。此前把“买次数用途”当成不参与任务计数的依据不成立；俄文原话也只说无法完成、钻被扣，没有明确说不能接取。

## 精准时序

玩家反复选择的公会格`type2/slot10/quest13`，最早接取Req是北京时间11月1日 **22:05:17.458**。21:51:08.638刷新任务扣1000、21:51:22.604捐献扣5000，均在此前。当日首次买次数前总花17713，但不能都拼给后来新接的任务。

最早目标Req之后到22:21:58.157投诉，只有100/200/300三笔共 **600** 钻消费；此后22:49又花10，至本次数据水位总上限610。Req不等于接取成功，格号/questId也不等于任务cfg。若该格确为成功新接的440/1002，PreTrace=1只计接后行为，当时最多600不足当前全部钻石任务的最小目标5000。这里提供可验证的正常未完成条件，并没有证明玩家实际进度是600。

## 真实源码执行

固定`origin/master`提交`4cdbb11f1114365b904bd557a05d15209e4e597b`，没有把它当生产版本。通过Roslyn抽取真实接取、买次数、Storage扣道具、Res扣资源、TriggerUsedItem、TaskDataHandler、条件回调方法，并执行完整真实TaskManager、CommonTaskUpdater、EventContainer。基础存储、配置记录和网络为测试壳，不改业务方法。

6项场景全部通过，进程exit0：已接440/1002后进度100→300→600；接前花600不追溯，接后其他正常用途50可计；建筑441任务扣钻不增长；已完成未领奖任务不重启；4500起购买后4600→4800→5000完成；GM原因和显式triggerTask=false不计。

当前Item1002配置Type1、IsCount1，`guild_regatta`不是GM排除原因。扣钻默认triggerTask=true，计数回调发生于buyTimes递增之前，完成时取消监听也正常。440/1002的8项任务目标为5000/15000/6500/20000、PreTrace全部1；Score110/250是奖励积分，不能当目标数。

## 玩家证据与未决

11:21新鲜回拉仍16条消息、3句俄文，无附件、任务名、目标或进度数字。全用途Item1002共206条资产，消费97条；新查task20仍0（它是领奖完成，不是接取）。资产水位到11月2日10:57:23.257，活动到10:56:13.239。

真实cfg/接取成功/开始时间/当前progress仍缺，不能把总花费95,915或最早个人接取尝试后85,244直接当有效进度。6995未执行，本轮没有新增GM、审批或猜接口。旧占用、身份错配、生产版本差异也未被本轮状态数据确认。

下一步只读拿活动`7701995844969693184`的curTask(type/slot/questId/cfgId/progress/completed)、对应板槽cfgId/questId/startTime、personalTasks[0]和buyTimes，按实际部署cfg及成功接取时点过滤本目录流水。若有效已接440/1002却未增长才判异常；若已增600但目标5000，是正常未完成。不要要求玩家再花钻试错，不无条件清槽/退款。

所有改动仅本目录新证据；未改业务代码/配置/生产/Jira，未外发消息。唯一机器结论入口为`conclusion.json`；原件、源码哈希、精准时序和可复跑探针均已索引。
''',encoding='utf-8')
print(json.dumps({'classification':result['diagnosis']['classification'],'conclusion':str(R/'conclusion.json'),'probe_exit':v['exit_code'],'evidence_files':len(critical)},ensure_ascii=False))
