import pathlib,json,datetime as dt,hashlib,sys
sys.stdout.reconfigure(encoding='utf-8');R=pathlib.Path('.');TZ=dt.timezone(dt.timedelta(hours=8))
def read(n):return json.loads((R/n).read_text(encoding='utf-8-sig'))
def save(n,d):(R/n).write_text(json.dumps(d,ensure_ascii=False,indent=2,default=str)+'\n',encoding='utf8')
results=read('probe_results.json');assert len(results['scenarios'])==5
normal=[s for s in results['scenarios'] if s['result']=='PASS_EXPECTED_RULE'];conditional=[s for s in results['scenarios'] if s['result']=='CONDITIONAL_FAULT_REPRODUCED_NOT_PLAYER_PROVEN'];assert len(normal)==2 and len(conditional)==3
assert normal[0]['blocked']['cost']==600 and normal[0]['blocked']['LastError']==1017266 and normal[0]['afterClaim']['curReleased']
assert conditional[0]['LastError']==1017274 and all(s['LastError']==1017266 for s in conditional[1:])
assert not (R/'probe_run_final_stderr.log').read_text(encoding='utf-8-sig').strip()
final=read('readonly_gm_detail_final.json');flow=read('readonly_gm_process_final.json');assert final['data']['id']==6995 and all(x.get('returnInfo') is None and x.get('executeTime')==0 for x in final['data']['contents'])
status=read('status.json');status['last_checked_at']='2026-11-02T10:36:46+08:00';status['final_process_statuses']=[x['status'] for x in flow['data']];status['final_detail_file']='readonly_gm_detail_final.json';status['final_process_file']='readonly_gm_process_final.json';status['polling_stopped']=True;save('status.json',status)
(R/'status.md').write_text('# 只读状态查询6995\n\n玩家2086290 / 2280，既有纯读取命令 `guildregattashow`。固定master实现只读取状态并拼字符串。\n\n最后回查 **2026-11-02 10:36:46+08:00**：流程status=1→2，详情returnInfo=null、executeTime=0。**待后台审核，未执行，未得到玩家状态。** 未审批、未绕过、已停止轮询。可审核人仅在原始流程回包本机保留，汇总不展示身份。\n\n[GM操作列表](https://igame.tap4fun.com/#/toolbox/gm) · [官方详情API](https://webgw-cn.tap4fun.com/ark/gm-operate/detail?id=6995) · [官方流程API](https://webgw-cn.tap4fun.com/ark/gm-operate/getProcess?id=6995)。API链接需既有认证，不冒充UI详情深链。\n',encoding='utf8')
manifest=read('source_manifest.json');manifest.append({'ref':results['fixedRef'],'path':'client/Assets/Scripts/CSShared/Common/ErrCode/ErrCode.Activity.cs','snapshot':'error_activity.cs','sha256':hashlib.sha256((R/'source'/'error_activity.cs').read_bytes()).hexdigest()});save('source_manifest.json',manifest)
validation={'verified_at':dt.datetime.now(TZ).isoformat(),'command':'dotnet run --project ActualMethodProbe.csproj --verbosity quiet','working_directory':str(R.resolve()),'exit_code':0,'final_stdout':'probe_run_final.log','final_stderr_empty':True,'real_method_execution':True,'source_ref':results['fixedRef'],'scenarios':5,'normal_scenarios_passed':2,'constructed_mismatch_scenarios_observed':3,'product_files_modified':False,'main_or_old_worktree_built':False,'existing_isolated_worktree_readonly_inventory':'C:/x3p-wt-regatta-startup-fix-20261030 had existing in-flight edits; not modified or built','production_query':'6995 pending approval; no returnInfo','limitations':results['limitations']};save('validation.json',validation)
conclusion={
'case':'AI-43992','user_id':'2086290','server_id':'2280','phase':'actual_method_probe_complete_waiting_approved_readonly_state','generated_at':dt.datetime.now(TZ).isoformat(),
'diagnosis':{'player_verdict':'UNCONFIRMED_PENDING_ACTUAL_STATE','verified_flow_verdict':'NORMAL_COMPLETED_UNCLAIMED_TASK_BLOCKS_NEW_ACCEPT_AND_CAN_BE_CLAIMED','summary':'真实方法已验证：有效已完成首任务未领奖时，买600钻仍不能接另一格；选另一公会格0进度是该格未接取，回原个人格能正常领奖释放。合法链路未发现显示/状态损坏。构造过期/不一致快照能隐藏领奖入口，但未证玩家命中，不能据此给本案定BUG。','what_is_now_definite':'“完成未领奖→买次数→另一公会格0→互斥”这个行为组合本身不是BUG；“点回原个人格是否显示领奖”是下一条有判别力的事实。','cannot_cross':'历史首次接取成功Ack、实际curTask/板槽及当前客户端数据仍缺；禁止把本地构造前提当生产玩家状态，也禁止把master当生产/DLC真实版本。'},
'production_readonly_query':status,
'actual_method_evidence':{'fixed_source_ref':results['fixedRef'],'selection':'Roslyn按名称抽取原方法体；仅移除region行；未重写判断或状态变更','server_methods':['CheckGuildRegattaCanAccept','GuildRegattaPersonalTaskOp','GuildRegattaUnionTaskOpAsync','GuildRegattaSetTaskProgress','RefreshGuildRegattaTaskListen','ClearGuildRegattaCurTask','OnGuildRegattaTaskOpReq','OnGuildRegattaBuyChanceReq','OnGuildRegattaTaskRewardReq'],'client_methods':['GetTask','IsMine','GetState','GetStateText','RefreshSelection','OnBtnActionTrigger','OnGuildRegattaAck'],'shared_methods':['GuildRegattaAlgorithm whole source','GuildRegattaUtils.GetMaxTimes'],'faked_boundaries':['configuration values and unrelated task selection','clock/player eligibility preconditions','storage debit backend','union RPC score acknowledgement and BI sink','Unity widgets/event dispatch/navigation'],'not_proven':['Unity真实画面/触摸/生命周期','生产真实服务器程序集','4654/4710历史DLC实际二进制差异或来源','错配状态能否由合法生产流程自然产生']},
'verified_scenarios':results['scenarios'],
'precise_decision_table':[
{'when':'两端curTask均有效为已完成个人slot0，板槽type/slot/questId匹配','actual_test':'买100/200/300扣600后仍HasTask1017266；原格250/250、Claim，真实领奖清curTask并加60分，重复领奖被拒','verdict':'正常互斥；若玩家只选了别的格，属于当前任务定位/引导问题，不是购买未到账。'},
{'when':'仅客户端个人板槽questId过期，服务端板槽正确','actual_test':'所选个人格显示0/250和Accept；服务端先验questId，返回TaskNotFound1017274','verdict':'错配表象能复现；须拿两端板槽才可证明本玩家命中。'},
{'when':'服务端curTask.questId与服务端个人板槽questId不一致','actual_test':'客户端镜像同样错配时0/250+Accept，服务端curTask仍占用返回HasTask1017266；当前格正常Refresh被禁止，不能由本探针合法刷新制造该错配','verdict':'显式注入的孤儿状态可复现领奖入口丢失；尚无自然形成链或玩家实证。'},
{'when':'服务端当前任务合法，客户端快照缺curTask但板槽身份正确','actual_test':'客户端0/250+Accept，服务端HasTask1017266；本次错误Ack只弹提示和本地刷新，未主动拉权威状态','verdict':'显式注入过期快照可复现；没有执行历史DLC二进制，不能归因DLC回退。'}],
'next_step':'等待后台审核只读单6995后读取detail.returnInfo；优先核cur是否个人slot0/9315001、progress250且completed及used/buy。若如此，再取当前个人slot0点击后的画面/客户端字段判断入口是否匹配；GMShow不含questId，不能单独排除身份错配。无需再购买或清任务。',
'minimum_extra_fields':['server curTask(type/slot/questId/cfgId/progress/completed)','server personalTasks[0](cfgId/questId/startTime)','client same curTask and board slot fields, current selection','buyTimes/usedTimes/passLevel'],
'actual_changes':{'product_code':'none','configuration':'none','production_player_data':'none; readonly operation not yet executed','igame_operation_record':'readonly GM request6995 registered, pending approval','jira':'none','external_messages':'none','new_files_only':str(R.resolve())},
'validation':validation,
'failed_probe_iterations':'probe_run.log/compile_errors.txt为测试边界漏依赖；probe_run2_stderr.log反证了原先客户端quest错配会返回HasTask的假设，最终按真实TaskNotFound区分；被测业务方法没有修改。',
'evidence':[{'file':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(R.iterdir()) if p.is_file() and p.name not in ['conclusion.json','findings.md']]}
save('conclusion.json',conclusion)
md='''# AI-43992：真实方法验证结果

**合法“已完成未领奖”链路正常，玩家本案仍待只读状态。** 不能因AI43902正常就推断本案非BUG；也不能把人工注入的错配状态当成本玩家已中BUG。

独立目录运行 `dotnet run --project ActualMethodProbe.csproj --verbosity quiet`，最终exit0，5场景通过。Roslyn直接抽取固定master的接取、完成、买次数、领奖、任务板状态/按钮及错误Ack方法；仅配置/存储/RPC/UI控件等边界替身。未在主仓或旧worktree构建。

|前提|真实方法结果|判定|
|---|---|---|
|有效个人slot0已完成未领奖，买100/200/300共600钻|另一公会格0/15、接取，返回1017266；回个人格250/250、领奖，成功后清curTask、加60分；重复领奖被拒|正常互斥，合法链路未损坏|
|仅客户端个人槽questId错配|0/250、接取；服务端先校验板槽，返回1017274任务不存在|可复现错配表象，未证玩家状态|
|服务端curTask与板槽questId不一致|0/250、接取；返回1017266|人工注入孤儿状态，未证自然形成链|
|服务端任务合法、客户端快照缺curTask|0/250、接取；返回1017266，错误Ack只做本地刷新|人工注入过期快照；未运行4654/4710二进制，不能归因DLC|

另验证当前个人格刷新会被拒绝，未通过正常刷新制造错配。这里是实际方法执行，**不是Unity画面/触摸验收**，也不证明历史生产状态。

现成纯读取 `guildregattashow` 已提交为**6995**。最后回查11/2 10:36:46：流程status=2、returnInfo=null、executeTime=0，仍待后台审核，未取得状态；未审批或绕过，已停止轮询。详情和官方链接见 `status.md`。

下一步只需放行6995后读回cur/progress/completed、used/buy。如果是有效已完成个人slot0，再核点击原个人格是否有领奖；若没有，要取两端curTask与personalTasks[0]的questId。Show命令不输出questId，不能单靠它排除身份错配。**不再让玩家买次数，不清槽、不退款、不改生产。**

最终证据：`probe_results.json`、`probe_run_final.log`、`validation.json`、`source_manifest.json`、`error_code_values.json`。早期probe日志属于夹具补全/预期纠正，最终exit0结果为准；业务源码未改。\n'''
(R/'findings.md').write_text(md,encoding='utf8')
print(json.dumps({'conclusion':str((R/'conclusion.json').resolve()),'scenarios':5,'probe_exit_code':0,'readonly_gm':6995,'status':'PENDING_APPROVAL_NOT_EXECUTED','validation':'PASS'},ensure_ascii=False))
