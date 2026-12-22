import pathlib,json,datetime as dt,hashlib
R=pathlib.Path(__file__).resolve().parent
OLD=R.parents[1]/'rose_case'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def rows(n):return read(R/(n+'.json'))['rows']
latest=read(R/'aics_latest.json');msgs=latest['messages']
players=[x for x in msgs if x.get('sender')=='PLAYER' and x.get('content')]
draws=rows('latest_date_events')
post=[x for x in draws if x['created_at']>='2026-11-02 02:50:57.961']
counts=[json.loads(x['event_paramter']) for x in post]
assert sum(x['drawCardNum'] for x in counts)==14
assert sum(x['consume'] for x in counts)==14
assert len(rows('latest_activity'))==1
assert json.loads(rows('latest_activity')[0]['attribute1'])['taskCfgId']==9315001
log_names=['guild_accept_window','player_accept_all','accept_warnings','guild_bi_window']
for n in log_names:
 x=read(R/(n+'.json'));assert x['returncode']==0 and not x['saturated'];assert len(x['rows'])<1000
assert not rows('accept_warnings')
reqs=[{'timestamp':x['timestamp'],'line':x['line'].strip()} for x in rows('guild_accept_window') if 'GuildRegattaTaskOpReq:' in x['line']]
assert len(reqs)==2 and all('ServerPlayer[2599280]' in x['line'] for x in reqs)
guild=rows('guild_task_rewards');assert len(guild)==9
assert all(json.loads(x['attribute1'])['taskType']==1 for x in guild)
login=rows('login_versions');assert all(x['attribute4']=='4710' for x in login if x['created_at_str'].startswith('2026-11-02'))
assert len({x['device_id_sha256'] for x in login})==1
files=[]
for p in sorted(R.glob('*.json')):
 if p.name in ['conclusion.json','validation.json']:continue
 files.append({'file':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
source_names=['DateMemoryMeta.cs','TriggerMeta.cs','TaskDataHandler.cs','CommonTaskUpdater.cs','TaskManager.cs','ActivityGuildRegattaCondition.cs','ActivityMeta.GuildRegatta.cs']
sources=[{'path':str(OLD/'source'/n),'sha256':hashlib.sha256((OLD/'source'/n).read_bytes()).hexdigest()} for n in source_names]
manifest=read(OLD/'source_manifest.json')
result={
 'goal':'明确AI-44008玫瑰进度0是否存在已证功能BUG，给分类及最小下一步。只读取证。',
 'created_at':dt.datetime.now().astimezone().isoformat(),
 'ticket':'AI-44008','user_id':'2599280','server_id':'2660','activity_id':'7701995844969693184',
 'classification':'高优先级待证BUG',
 'confirmed_functional_bug':False,
 'is_normal_mechanism':False,
 'summary':'玩家接取后14次约会抽卡及14朵玫瑰消耗已证；进度0尚缺接取成功、实际任务cfg和curTask。没有找到确定代码缺陷，也没有后来完成/玩家自解证据，不能判正常或已修复。',
 'new_evidence':{
  'aics_message_count':len(msgs),'aics_queried_at':latest['queried_at'],
  'last_player_bjt':dt.datetime.fromtimestamp(players[-1]['createdAt']/1000,dt.timezone(dt.timedelta(hours=8))).isoformat(),
  'last_player_quote':players[-1]['content'],
  'post_request_draws':len(post),'post_request_draw_count':14,'post_request_rose_consume':14,
  'player_task_rewards':rows('latest_activity'),
  'guild_rewards_count':9,'guild_rewards_all_personal':True,
  'accept_requests':reqs,
  'accept_window':'2026-11-02 02:49:00–02:55:30 +08:00',
  'other_player_regatta_accept_requests_in_same_server_window':0,
  'warning_error_rows_in_window':0,
  'log_row_counts':{n:len(rows(n)) for n in log_names},
  'warehouse_watermarks':rows('watermarks'),
  'patch_version_bjt_nov2':'4710 for all 4 observed logins; no observed rollback in this window',
  'version_boundary':'attribute4仅为登录上报patchVer；同设备哈希不证明资源文件/安装完整。没有把本案归为DLC回退。'
 },
 'source_review':{
  'ref':manifest[0]['ref'],
  'result':'固定源码未见可证计数丢失缺陷；未运行镜像测试或修改共享运行环境。',
  'chain':[
   'DateMemoryMeta.Msg.cs OnDateMemoryDateReq把req.times原值传入TryDate。',
   'DateMemoryMeta.cs:373-374 TryDate成功分支先TriggerDateDrawTimes(times)，随后记录DateDrawCard(times)。十连传10，无按一次请求只加1的固定逻辑。',
   'TriggerMeta.cs:903-905向DateCardDrawCount派发drawTimes；TaskDataHandler.AddTriggerData使用增量value派发。',
   'ActivityGuildRegattaCondition.cs:60以ComparedNew刷新TaskManager；AFRESH初始化0被忽略，后续CommonTaskUpdater.ModifyTaskProgress用curProgress+value，Count15时应累计到14且未完成。',
   'server ActivityMeta.GuildRegatta.cs:494-562仅在联盟成功Ack后创建curTask并刷新监听；Req不等于接取成功。',
   'client UIActvGuildRegattaBoard.cs:285 IsMine要求curTask.type/slot/questId均匹配选中格；:398否则详情显示0。未取得本玩家选中状态，不能把此机制定为本案原因。'
  ],'source_hashes':sources
 },
 'rejected_conclusions':[
  '14不足15只解释未完成，不能解释进度0；不能据此排除BUG。',
  '两次请求不证明两次接取成功；02:50:38在旧任务领奖前，02:50:57在领奖后，均无成功Ack。',
  '同窗无竞争请求/异常、同公会正常完成个人任务，不证明该公会slot15接取成功或该任务计数正常。',
  '未取得远航截图，原两附件是黑市周常；不能确认玩家看到的是自己的当前任务。',
  '源码链连通与上报版本稳定不能替代生产实际配置、运行时监听状态和复现证据。'
 ],
 'unresolved':['实际接取成功Ack及cfgId（9312571仅候选）','故障时服务端curTask.progress/completed/type/slot/questId及客户端选中格','生产实际运行源码/资源及任务监听状态'],
 'minimal_next_step':'请有获准存档/只读诊断权限的负责人获取故障时该玩家guildRegattaData.curTask完整字段与公会slot15/quest6快照、对照客户端选中格。若progress14则查显示/同步；若实际800任务progress0且接取成功则查服务端监听。当前已有官方只读接口未提供任务状态，不猜路径、不写GM、不让玩家追加消耗验证。',
 'changes':{'code':'none','config':'none','production':'none','jira':'none','outbound_messages':'none','artifacts':str(R)},
 'validation':{'status':'PASS for evidence integrity, functional defect remains unconfirmed','checks':['最新AICS26条且无新完成回报','新查询14抽=14消耗，与上轮扣1022的89→75一致','玩家远航领奖仅旧任务9315001一次','同公会当日9次领奖全为个人任务，无本slot/cfg旁证','四组Loki均exit0且未达1000，无时间跨度超过24h','数仓覆盖投诉窗口到09:59','仅只读源码与查询，无构建/部署/清库/生产修改']},
 'evidence_files':files
}
(R/'conclusion.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(R/'validation.json').write_text(json.dumps({'verified_at':result['created_at'],**result['validation'],'source_hashes':sources,'evidence_files':files},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
report='''# AI-44008：15玫瑰任务进度0

受众最关心：这是否是已证功能BUG，以及还缺哪一项证据才能处理。

**分类：高优先级待证BUG。不能判正常机制，也不能宣称已修复。**

已证接取请求后发生14次约会抽卡、消耗14朵玫瑰。14不足15能解释未完成，解释不了“0”。最新AICS仍26条，玩家最后反馈仍是11月2日02:54:59的进度0，数仓水位到09:59仍没有新的远航领奖或后续第15抽；唯一领奖是02:50的旧任务9315001。

新增短窗证据发现02:50:38和02:50:57两次接取同公会slot15/quest6，前一次在旧任务领奖前。两次都只有请求，未得到成功回包或真实cfg。02:49–02:55:30同服没有其他玩家远航接取请求、没有warn/error；该公会当天9次领奖全为个人任务，不能证明本公会任务状态。

固定源码显示十连传入times=10，成功抽卡触发约会计数，AFRESH任务按增量累加；未找到确定缺陷。界面仅在选中格的type/slot/questId与curTask匹配时显示进度，否则显示0；缺本玩家的实际状态和远航截图，不能把这个机制当作本案根因。11月2日4次登录上报patchVer均4710，未见版本回退；仅代表上报值，不证明完整包体。

**最小下一步：获取故障时服务端curTask完整字段和公会slot15/quest6快照，再对照客户端选中格。** progress=14则查显示/同步；已成功接取800任务但progress=0则查监听链。现有已登记只读接口缺少该状态，不猜接口、不执行GM、不让玩家再花玫瑰验证。

本轮仅增加该目录的证据、SQL、结论与验证文件，没有修改游戏代码、配置、生产、Jira或发送外部消息。原始证据、固定源码哈希、查询水位和检查结果见conclusion.json与validation.json。源码核查不是生产复现，故仍保留待证。
'''
(R/'结论.md').write_text(report,encoding='utf-8')
print(json.dumps({'classification':result['classification'],'watermarks':rows('watermarks'),'checks_passed':len(result['validation']['checks']),'files':len(files)},ensure_ascii=False))
