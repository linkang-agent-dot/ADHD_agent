import pathlib,json,subprocess,hashlib,datetime as dt,re
R=pathlib.Path(__file__).resolve().parent/'client_counter_review';S=R/'source';S.mkdir(parents=True,exist_ok=True)
REF='888ec34f0f6d8d0eb9a42e67705430c504319b25'
paths={
 'condition.cs':'client/Assets/Scripts/CSSharedHotfix/Game/Activity/ActivityTriggerConditions/ActivityGuildRegattaCondition.cs',
 'client_activity.cs':'client/Assets/Scripts/Entity/Player/Activity/ActivityMeta.cs',
 'client_regatta.cs':'client/Assets/Scripts/Entity/Player/Activity/ActivityMeta.GuildRegatta.cs',
 'board.cs':'client/Assets/Scripts/UI/ActvGuildRegatta/UIActvGuildRegattaBoard.cs',
 'server_regatta.cs':'server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.GuildRegatta.cs',
 'server_activity.cs':'server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.cs',
 'regatta.proto':'client/Assets/TFWConfig/Protobuf/activityGuildRegatta.proto',
 'activity.proto':'client/Assets/TFWConfig/Protobuf/activity.proto',
 'PlayerMetaBase.cs':'client/Assets/Scripts/Entity/Player/PlayerMetaBase.cs',
 'ClientPlayer.cs':'client/Assets/Scripts/Entity/ClientPlayer.cs'}
manifest=[];texts={}
for name,p in paths.items():
 raw=subprocess.check_output(['git','show',REF+':'+p],cwd=r'C:\x3-project');(S/name).write_bytes(raw);texts[name]=raw.decode('utf-8-sig');manifest.append({'ref':REF,'path':p,'snapshot':'source/'+name,'sha256':hashlib.sha256(raw).hexdigest()})
def save(n,d):(R/n).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
save('source_manifest.json',manifest)
anchors=[]
needles={
 'condition.cs':['protected override void OnInit()','private void OnActivityTaskListUpdate','void ITaskDataProvider.SetTaskProgress','long ITaskDataProvider.GetTaskProgress'],
 'client_activity.cs':['private void OnUpdateActivityDatasNtf'],
 'client_regatta.cs':['public GuildRegattaPlayerData GetGuildRegattaData','private void OnGuildRegattaAck','private void OnGuildRegattaTaskOpAck'],
 'board.cs':['protected override void RegisterEvent()','private void OnRefreshUI','private void Refresh()','private static bool IsMine','private bool IsMine','var progress = IsMine'],
 'server_regatta.cs':['private void RefreshGuildRegattaTaskListen','public void GuildRegattaSetTaskProgress','private async ValueTask OnGuildRegattaTaskOpReq'],
 'server_activity.cs':['public void UpdateClientActivityData'],
 'regatta.proto':['message GuildRegattaCurTask','message GuildRegattaPlayerData'],
 'activity.proto':['GuildRegattaPlayerData guildRegattaData = 77','message UpdateActivityDatasNtf'],
 'PlayerMetaBase.cs':['public IEventMgr Event => Player.Event'],
 'ClientPlayer.cs':['public IEventMgr Event => EventMgr.I']}
for name,ns in needles.items():
 lines=texts[name].splitlines()
 for needle in ns:
  for i,line in enumerate(lines,1):
   if needle in line:anchors.append({'file':'source/'+name,'repo_path':paths[name],'line':i,'needle':needle})
save('source_anchors.json',anchors)
assert 'var progress = IsMine(data, mSelType, mSelSlot, task) ? data.curTask.progress : 0;' in texts['board.cs']
assert 'public IEventMgr Event => Player.Event' in texts['PlayerMetaBase.cs'] and 'public IEventMgr Event => EventMgr.I' in texts['ClientPlayer.cs']
assert '#if !_CLIENTLOGIC_' in texts['condition.cs'] and 'taskManager.RefreshTasks(taskIds' in texts['condition.cs']
assert 'Data.activityDict[activityItem.activityId] = activityItem;' in texts['client_activity.cs']
assert 'int64 progress = 5;' in texts['regatta.proto'] and 'GuildRegattaCurTask curTask = 6;' in texts['regatta.proto']
c={'scope':'Freshmaster客户端真实远航同步与进度展示链，不重复服务器计数探针。','source_ref':REF,'verified_at':dt.datetime.now().astimezone().isoformat(),'classification':'未发现确定的客户端计数刷新缺陷；排除本链依赖客户端800/440监听而漏注册的假设','case_classification_unchanged':['AI-44008原0进度仍未定因','AI-43992原任务未完成仍未定因'],'two_layer_evidence':[
 {'layer':'服务端权威进度与下发','evidence':'GuildRegattaSetTaskProgress写cur.progress后每次都UpdateClientActivityData；成功TaskOp也调用该整包推送。UpdateActivityDatasNtf.activities保存ActivityItem，协议guildRegattaData=77→curTask=6→progress=5均普通客户端字段。'},
 {'layer':'客户端替换数据、全局事件与任务板取值','evidence':'OnUpdateActivityDatasNtf替换Data.activityDict后Fire OnRefreshActivityData。PlayerMetaBase.Event→Player.Event→EventMgr.I，与Board.RegisterEvent订阅同一总线；Board.Refresh每次重新GetGuildRegattaData，匹配type/slot/questId时直接读curTask.progress。TaskOpAck另发OnRefreshGuildRegattaUI，同样触发Refresh。'}
 ],'listener_question':'ActivityGuildRegattaCondition的OnActivityTaskListUpdate注册、TaskManager及SetTaskProgress受#if !_CLIENTLOGIC_保护，只在服务端运行。客户端不需要注册800或440的TaskManager来显示进度；不存在由缺客户端监听导致此任务板恒0的缺口。本链用RefreshGuildRegattaTaskListen构造cur.cfgId列表→OnActivityTaskListUpdate→TaskManager.RefreshTasks，没有调用GetActivityTaskCfgIDs。','normal_selection_boundary':'选中别的type/slot/questId显示0为明确规则，本报告没有把它造为BUG。','remaining_gap':'未取得原玩家收到的Ntf、实际curTask及选中格；源码通路存在不能证明历史消息已到达，也不能判该玩家非BUG。需要官方服务器查询实际cur/槽位快照，必要时再与实际客户端同屏比对。','tests':'未添加镜像测试或任意非法state红例；本轮为真实固定源码、协议和事件总线三层静态核查与哈希验证。','fix_mr':'没有确定可达根因，不制作推测性MR；确证红例后再指定owner文件。','mutations':'仅本证据目录新增快照/报告；未改产品或业务状态。'}
save('conclusion.json',c)
(R/'结论.md').write_text('''# 客户端0进度同步假设核查

未发现确定的客户端刷新缺陷；排除“需要客户端注册800/440监听但漏注册，导致任务板恒0”的假设。原玩家案件仍未定因。

第一层：服务端每次计数写curTask.progress后整包推送；协议ActivityItem.guildRegattaData→curTask→progress均普通同步字段。

第二层：客户端UpdateActivityDatasNtf替换活动字典后发OnRefreshActivityData；其Player.Event实际就是EventMgr.I，与任务板订阅同总线。任务板Refresh重新取数据，匹配type/slot/questId后直接显示curTask.progress。接取Ack也另发刷新事件。客户端不通过TaskManager算显示进度，OnActivityTaskListUpdate/TaskManager的服务端编译分支完整存在。

没有把选中其他格子显示0当BUG，没有造非法state红例，也未重跑旧探针充当新证据。缺原玩家真实cur/Ntf/选中格；这份源码证据不能证明原玩家非BUG，暂不做推测性MR。

固定源888ec34、10份快照哈希及具体行号见source_manifest.json和source_anchors.json。
''',encoding='utf-8')
assert all(hashlib.sha256((R/x['snapshot']).read_bytes()).hexdigest()==x['sha256'] for x in manifest)
print('CLIENT_CHAIN_VERIFIED',len(manifest),'source hashes;',len(anchors),'anchors; no runtime/personal-case correctness claim')
