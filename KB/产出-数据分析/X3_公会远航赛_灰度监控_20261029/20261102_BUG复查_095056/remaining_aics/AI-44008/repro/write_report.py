import pathlib,json,datetime as dt,hashlib,csv
R=pathlib.Path(__file__).resolve().parent
def read(n):return json.loads((R/n).read_text(encoding='utf-8-sig'))
probe=read('probe_result.json');assert probe['passed']==15 and all(x['pass'] for x in probe['results'])
manifest=read('source_manifest.json')
assert all(hashlib.sha256((R/'source'/x['snapshot']).read_bytes()).hexdigest()==x['sha256'] for x in manifest)
process=read('read_only_gm_process.json');assert process['response']['data'][-1]['status']==2
detail=read('read_only_gm_detail.json');assert not any(x.get('returnInfo') for x in detail['response']['data']['contents'])
final_status=read('read_only_gm_final_status.json');assert final_status['getProcess']['data'][-1]['status']==2
assert not any(x.get('returnInfo') or x.get('executeTime') for x in final_status['detail']['data']['contents'])
with (R/'source'/'TaskType__TaskType.tsv').open(encoding='utf-8-sig',newline='') as f:table=list(csv.reader(f,delimiter='\t'))
header=table[5];type800=next(dict(zip(header,r)) for r in table[6:] if r[0]=='800')
assert type800['EnumName']=='DateCardDrawCount' and type800['RefreshCount']==''
assert type800['EventTxt'].count('{')==1 and type800['EventTxt2'].count('{')==1
result={
 'goal':'推进AI44008到可复现或取得判定证据，使用真实生产方法而非镜像实现。',
 'verified_at':dt.datetime.now().astimezone().isoformat(),
 'verdict':'隔离真实源码计数机制正常，未复现成功接取后的0进度BUG；原玩家案仍待唯一关键生产状态快照。',
 'case_classification':'待证，不能因探针正常或14不足15判原玩家非BUG',
 'new_concrete_evidence':probe,
 'production_state_read':{
  'command':'guildregattashow','server':'2660','user':'2599280','operation_id':6994,
  'source_review':'固定master的GMGuildRegattaShow及GetActivityIdsByType/GetActivityData只读，已获root明确授权，仅提交此命令一次',
  'result':'已提交，审核中，尚未到服执行；当前returnInfo为空，executeTime0。不得宣称已取得curTask。',
  'process_time':process['at'],'process_statuses':[x['status'] for x in process['response']['data']],
  'last_detail_time':final_status['queried_at'],
  'next_action':'用户在iGame审核放行6994后，仅GET现有操作detail取得结果，不重提、不代审、不绕过。读取的是执行当时当前状态，仍非02:50历史存档。'
 },
 'test_implementation':{
  'source_ref':probe['source_ref'],'manifest':'source_manifest.json','source_snapshots':len(manifest),'extraction_manifest':'extracted_methods.json',
  'real_methods':'TryDate、TriggerDateDrawTimes、GuildRegattaUnionTaskOpAsync、CheckGuildRegattaCanAccept、RefreshGuildRegattaTaskListen、GuildRegattaSetTaskProgress、ActivityGuildRegattaCondition任务刷新与ITaskDataProvider方法、UI GetTask/IsMine及RefreshSelection原进度表达式',
  'real_full_files':'CommonTaskUpdater、TaskManager、TaskDataHandler、ITaskUpdater、IEventTriggerDataProvider、CommonTaskType.Ex、EventConst、TaskConst、DateMemoryConst；EventTaskType/TaskType约会字段也由真实生成代码抽取',
  'configuration':'实际TSV读取9312571，TaskType800/Count15/PreTrace1；800任务文本唯一占位符产生ParamCount1、RefreshCount空，与隔离表边界一致。',
  'controlled_boundaries':['资源数量/扣除、奖励与回忆积分服务','假时钟、活动有效期与固定主表返回','协议容器、存储字典、可重入事件容器','联盟网络返回成功/失败Ack','TaskType运行时表返回ParamCount1，800值由真实源配置独立核对','客户端只验证真实GetTask/IsMine和原进度表达式，不运行Unity渲染/网络合并'],
  'important_limit':'没有运行整个客户端/生产程序集，未验证上线实际版本、真实消息路由、注册生命周期及内存状态。没有借用或改动脏worktree，没有部署、清库或重启。'
 },
 'narrowed_branches':[
  '成功接取800任务且监听有效，10+4在实际方法得到14；纯十连按1计或AFRESH初始化抹零的固定代码缺陷未复现。',
  '真实接取方法返回失败时，curTask为空、查看任务格自然显示0；旧任务占位时也拒接。原案两次Req没有Ack，仍需状态区分。',
  '真实UI匹配条件可复现server14/UI0：选中slot或quest与curTask不同。原玩家没有远航截图，尚未证明是这种情况。',
  '在受控事件与存储边界内，TaskManager重载/重建正常保14且后续到15；实际进程热更后的注册生命周期不在本探针覆盖内。'
 ],
 'irreducible_missing_evidence':'6994审核放行后的实际cfg/progress/completed当前快照；若当前为14可证当前计数已收到14，若为0且cfg800需要官方完整状态/真实入口进一步查监听。任一当前值均不能回写成历史02:52状态。',
 'stage_ledger':{'isolated_real_method_test':'15/15 passed','readonly_gm_submitted':'6994 once','readonly_gm_executed':False,'current_player_state_obtained':False,'original_player_bug_confirmed':False,'fresh_status_at':final_status['queried_at']},
 'actual_changes':'新增本repro子目录内18份固定源快照、独立net8 Roslyn程序/桩边界、15项运行结果、GM请求/审核过程证据和本报告；未改游戏代码/配置/共享工作树/生产业务状态/Jira，未外发消息。',
 'validation':'PASS: 15项实际方法探针、18份源码哈希、800参数来源及6994审核状态；未确认原玩家功能BUG。'
}
(R/'conclusion.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(R/'源码复现与只读状态.md').write_text('''# AI-44008：源码复现与只读状态

受众最关心：是否已经复现玫瑰进度0，以及还差什么才能给原玩家定案。

**实际源码计数机制正常，成功接取后进度0没有复现。** 固定master `b5630381`，Roslyn原样抽取服务端真实接取、约会抽卡、计数回调和界面匹配方法，并整文件编译真实通用任务系统；从实际TSV载入公会任务9312571（800/15/AFRESH）。没有重写一份计数算法来测试。

15项验证全部通过：10连＋4单=14/15，正常选格显示14；再1抽完成15。重载/重建监听保留14并能继续完成，接取前3次免费不追溯。真实方法也复现了两条0的分支：联盟接取失败后没有curTask；当前任务为14但所选slot或quest不匹配时界面显示0。两者都尚未证为原玩家原因。

测试控制资源/奖励、存储、时钟、事件容器及联盟网络回包边界；没有运行Unity、生产进程或整个消息注册生命周期。实际800的ParamCount1、RefreshCount空已独立核对，约会事件字段与次数白名单来自真实源码。结果见 `probe_result.json`，源快照和SHA见 `source_manifest.json`，方法抽取位置及SHA见 `extracted_methods.json`。

**已找到并提交现成只读GM `guildregattashow`，操作6994，玩家2599280／2660服。** 固定源码确认它只读字段、返回cfg/progress/completed。GET流程证据显示1→2并有审核人列表，当前detail的returnInfo为空、executeTime=0，尚未到服执行。已停止重复轮询；不代审、不绕过、不重提。

下一步由用户在iGame审核放行6994后，仅GET该操作detail取真实当前状态。它能区分当前任务配置及服务器是否已收14进度，但属于执行当时快照，不能冒充02:50历史状态。当前测试通过仍不能用来把原玩家案判非BUG；14不足15也仍解释不了0。

本轮未改游戏、配置、共享工作树、生产业务状态或Jira，未外发。所有材料均在本repro目录，原有证据未覆盖。复跑命令：`dotnet run --project Probe.csproj -- <repro绝对路径>`。
''',encoding='utf-8')
print(json.dumps({'passed':15,'source_hashes':len(manifest),'gm_operation':6994,'gm_status':'pending approval','verdict':result['verdict']},ensure_ascii=False))
