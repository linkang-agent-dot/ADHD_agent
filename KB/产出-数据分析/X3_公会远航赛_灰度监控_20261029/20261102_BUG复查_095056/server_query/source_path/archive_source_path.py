import pathlib,subprocess,json,hashlib,datetime as dt
R=pathlib.Path(__file__).resolve().parent;S=R/'source';S.mkdir(exist_ok=True)
REF='b5630381ff322b0de5f61095bae9b30e3ef39206'
paths=[
 'server/ServerCommon/Modules/Entity/EntityModule.cs',
 'server/ServerCommon/Modules/Entity/EntityMetaBase.cs',
 'server/ServerCommon/Modules/DB/DBModuleBase.API.cs',
 'server/ServerCommon/Modules/DB/DBSlaveModule.cs',
 'server/ServerCommon/Modules/TelnetModule.cs',
 'server/GameServer/Modules/PlayerMgr.cs',
 'server/GameServer/Entity/ServerPlayer.cs',
 'server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.cs',
 'server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.GuildRegatta.Gm.cs',
 'client/Assets/Scripts/CSShared/Common/Const/MetaConst.cs',
 'client/Assets/Scripts/CSShared/Game/DataModel/ActivityData.cs',
 'client/Assets/Scripts/CSSharedHotfix/Common/Server~/Module/Ark/ArkModule.Players.cs',
 'client/Assets/Scripts/CSSharedHotfix/Common/Server~/Module/Ark/ArkModule.TmpCfg.cs'
]
manifest=[];anchors=[]
keys={
 'EntityModule.cs':['public T GetEntity<T>','public IEntity GetEntity('],
 'EntityMetaBase.cs':['protected TData Data','mDirty = true;'],
 'DBModuleBase.API.cs':['public Task<QueryResult<List<BsonDocument>>> FindRawAsync','public async Task<QueryResult<List<BsonDocument>>> FindRawAsync','projectionFields','findOpt = findOpt.Project(projection);'],
 'DBSlaveModule.cs':['ReadPreference = ReadPreference.SecondaryPreferred','mDB = mClient.GetDatabase(dbName);'],
 'PlayerMgr.cs':['public async Task<ServerPlayer> GetPlayerAsync','LoadEntityAsync<ServerPlayer>','AddPlayer(serverPlayer);'],
 'ActivityMeta.cs':['public ActivityItem GetActivityData(long activityId)'],
 'ActivityMeta.GuildRegatta.Gm.cs':['GMGuildRegattaShow()'],
 'MetaConst.cs':['public const string ACTIVITY = "activity";'],
 'ActivityData.cs':['public Dictionary<long, ActivityItem> activityDict'],
 'ArkModule.Players.cs':['private async Task OnGetPlayerCustomInfo'],
 'ArkModule.TmpCfg.cs':['private void OnTmpCfgGetData'],
 'TelnetModule.cs':['private async Task ExecuteScriptAsync','var script = ctx.ScriptState.Script.ContinueWith(code);']
}
for p in paths:
 b=subprocess.check_output(['git','-C',r'C:\x3-project','show',REF+':'+p]);dest=S/pathlib.Path(p).name;dest.write_bytes(b)
 manifest.append({'ref':REF,'path':p,'snapshot':dest.name,'sha256':hashlib.sha256(b).hexdigest()})
 for i,line in enumerate(b.decode('utf-8-sig').splitlines(),1):
  if any(k in line for k in keys.get(dest.name,[])):anchors.append({'path':p,'line':i,'text':line.strip()})
(R/'source_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(R/'source_anchors.json').write_text(json.dumps(anchors,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
result={
 'goal':'为官方服务器查询定位既有玩家远航数据只读字段链与离线DB读取契约，不重复网络查询。',
 'verified_at':dt.datetime.now().astimezone().isoformat(),'source_ref':REF,
 'memory_read':{
  'entity_module':'HEngine.EntityModule','method':'GetEntity<Play.ServerPlayer>(2599280L)','semantics':'only mEntities.GetValueOrDefault; no entity initialization',
  'component_name':'activity','meta_type':'Play.ActivityMeta','activity_id':'7701995844969693184',
  'field_chain':'GetMeta<Play.ActivityMeta>()?.GetActivityData(7701995844969693184L)?.guildRegattaData',
  'expression_candidate':'HEngine.Helper.ModuleHelper.GetModule<HEngine.EntityModule>().GetEntity<Play.ServerPlayer>(2599280L)?.GetMeta<Play.ActivityMeta>()?.GetActivityData(7701995844969693184L)?.guildRegattaData',
  'not_yet_network_contract':'该表达式仅代码侧候选，需官方服务器查询界面/接口确认表达式语法与结果编码后由主对话统一执行。',
  'null_boundary':'null表示未加载或活动缺失，不能直接判玩家无任务；不调用GetPlayerAsync强加载。',
  'dirty_boundary':'Data getter会标记mDirty，属于常规框架读取行为，不改任务/资产等业务值；按root明确口径不为此绕反射。'
 },
 'offline_read':{
  'module':'HEngine.DBSlaveModule','read_preference':'SecondaryPreferred','database_name':'Config.CommonCfg.gameDB + _ + Config.ServerID',
  'method':'DBModuleBase.FindRawAsync(FilterDefinition<BsonDocument> filter, SortDefinition<BsonDocument> sort=null, int limit=100, List<string> projectionFields=null,string colName=null)',
  'arguments':{'filter':{'_id':2599280},'limit':1,'projectionFields':['activity.activityDict'],'colName':'ServerPlayer'},
  'behavior':'Mongo Find/Limit/Project/ToListAsync only; no entity registration/load/settlement/save.',
  'expression_candidate':'await HEngine.Helper.ModuleHelper.GetModule<HEngine.DBSlaveModule>().FindRawAsync(MongoDB.Driver.Builders<MongoDB.Bson.BsonDocument>.Filter.Eq("_id",2599280L),limit:1,projectionFields:new System.Collections.Generic.List<string>{"activity.activityDict"},colName:"ServerPlayer")',
  'encoding_boundary':'返回QueryResult<List<BsonDocument>>；官方查询器如何显示/JSON编码待契约验证，不臆造endpoint。取activityDict后本地选本期，避免猜long-key字典在BSON为对象还是k/v数组。',
  'freshness':'读的是持久化从库快照，可能落后在线内存状态，不能当故障时历史快照。'
 },
 'fields_needed':['curTask.cfgId','curTask.type','curTask.slot','curTask.questId','curTask.progress','curTask.completed','unionData.tasks[15]','usedTimes','buyTimes','completedTasks','score'],
 'unhelpful_existing_routes':{
  'ArkModule.Players.OnGetPlayerCustomInfo':'仅Delay后return，无活动数据实现。',
  'ArkModule.TmpCfg.OnTmpCfgGetData':'仅枚举临时配置覆盖，不读玩家活动。'
 },
 'searched_scope':'GameServer及Hotfix模块、ServerCommon实体/DB/通用Telnet、共享Ark模块；先列文件后定点读取。所查范围未见QueryHandler命名，不能据此宣称不存在前端服务器查询功能。',
 'network_queries_executed':0,'game_modifications':False,'gm_submitted_or_approved':False,
 'next_step':'另一agent定位官方前端服务器查询API契约后，由其统一对两玩家执行已有只读读取；优先内存当前值，缺实体时使用官方离线组件查询或上述现成DB只读投影，不GetPlayerAsync强加载。'
}
(R/'conclusion.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(R/'服务器查询字段链.md').write_text('''# 服务器查询：远航玩家状态字段链

受众最关心：官方查询应读哪个现有对象，怎样避免加载玩家后触发业务初始化。

在线内存入口已核：`EntityModule.GetEntity<ServerPlayer>(uid)`仅字典取现存实体；活动组件名为`activity`，类型`Play.ActivityMeta`。从该组件调用`GetActivityData(7701995844969693184L)?.guildRegattaData`即可读`curTask`（cfgId/type/slot/questId/progress/completed）及公会槽位。常规Data getter会标脏但不改任务业务值，按主对话明确口径允许，不需要自行反射。

如果没有内存实体，不使用`PlayerMgr.GetPlayerAsync`回退：它会LoadEntityAsync并AddPlayer，可能触发生命周期。现成离线读取入口是`DBSlaveModule.FindRawAsync`，使用SecondaryPreferred。参数为`_id=2599280`、集合`ServerPlayer`、limit=1、投影`activity.activityDict`。实现仅Mongo查询/投影，不注册实体、结算或存盘。先取活动字典再本地选本期，避免猜长整型键BSON编码；持久化快照可能滞后内存。

完整方法签名、代码侧纯读表达式候选、边界和源码锚点见`conclusion.json`、`source_anchors.json`。表达式候选还不是已验证API参数，须结合另一agent找到的官方服务器查询前端契约再执行；本子任务没有任何网络调用。

此前custom_info为空有代码依据：它只Delay后return。临时配置getdata也只是覆盖项查询，不能取玩家活动。未审批或重提6994/6995，未改代码、玩家状态或Jira。
''',encoding='utf-8')
assert all(hashlib.sha256((S/x['snapshot']).read_bytes()).hexdigest()==x['sha256'] for x in manifest)
print(json.dumps({'source_snapshots':len(manifest),'anchors':len(anchors),'network_queries':0,'result':'online and offline read paths verified'},ensure_ascii=False))
