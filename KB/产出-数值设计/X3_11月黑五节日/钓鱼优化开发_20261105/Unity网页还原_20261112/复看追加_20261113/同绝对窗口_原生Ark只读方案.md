# 五个钓鱼配置同绝对窗口：原生Ark方案（历史v1，顶层await已失败）

**当前用[v2受管异步与精确清理方案](同绝对窗口_原生Ark只读方案_v2_异步与精确清理.md)。本页旧顶层await已实际CS0103且未部署，原始start因Center/Game时钟差已由root另选统一窗口；保留作调查历史，不能直接执行。**

root关心：用真实服务端活动同期开关，保证3080主玩法及四配套start/end逐毫秒相等，不为了验UI弱化GetRelated判断。本报告仅读当前C:/x3-project源码和DebugUtils脚本，未连telnet、未GM、未写源/缓存、未改时钟/数据库/服务。

## 最短可执行路径

未在本轮Center相关注册GM检索中发现同时支持五cfg+绝对起止的现成GM；GMDeployAsArkByCfgId公开转调DeployAsArkByCfgId每次取GameTime.Time，不能保证相等。已有Center Roslyn REPL可直接调用公开MessageSender API，批量构造固定时间的原生DeployArkActivityReq，不反射/调用私有创建方法。

工具：C:/x3-project/.agents/skills/DebugUtils/scripts/telnet_eval.py。
先由owner用现有服务器调试配置执行只读!status确认local/dev、Center65/node65（本轮未连接验证），再将下方**单行**UTF8表达式保存到root自管command文件；不要在命令参数里手写大整数或把代码拆成多行telnet输入。参数为：

```powershell
python C:/x3-project/.agents/skills/DebugUtils/scripts/telnet_eval.py --host 127.0.0.1 --port 23065 --timeout 180 --command-file <root保存的单行UTF8文件>
```

若正式DebugUtils server开关/拓扑尚未启用，应由root按现有skill配置；不能用手写socket绕guard。本任务不操作配置。端口23065来自当前TelnetModule源码23000+Config.NodeID，不以旧指南默认端口为准。

Center上下文：CenterPreloadModule.InitScript包含using Center、using cspb、var em=ModuleHelper.GetModule<EntityModule>()；TelnetModule默认import HEngine/HEngine.Helper/GameCommon/System/Collections.Generic/Linq/Threading.Tasks，并引用已加载非dynamic程序集。没有注入名为service/center的隐含实例；取模块使用ModuleHelper.GetModule<MessageSender>()。编译后切回main thread再运行，源码TelnetModule.cs:353–357。

以下是方案表达式，**未运行/未编译探针**：

```csharp
await ((Func<Task<string>>)(async () => { if (Config.ServerID != 65 || Config.NodeID != 65 || !(Config.EnvName == Config.EnvDefine.LOCAL || Config.EnvName == Config.EnvDefine.DEV)) throw new InvalidOperationException("Expected local/dev Center65"); const long start = 1794583823904L; const long end = 1794601823904L; if (end <= start || end <= GameTime.Time) throw new InvalidOperationException("Invalid/expired fixed window"); var sender = ModuleHelper.GetModule<MessageSender>(); var receipts = new List<object>(); foreach (var cfgId in new[] { 10072106, 10072107, 10072108, 10072109, 10072111 }) { var cfg = GameCommon.Cfg.CActvOnline.I(cfgId); if (cfg == null) throw new InvalidOperationException("Missing cfg " + cfgId); var arkId = GameCommon.IdGenerater.Instance.GenerateId(); var data = new Play.Model.DeployActivityItemData { id = arkId, activityConfigId = cfgId.ToString(), startTime = start, endTime = end, servers = new List<List<string>> { new List<string> { "3080" } } }; var req = new cspb.DeployArkActivityReq { activityData = Newtonsoft.Json.JsonConvert.SerializeObject(data) }; var cross = GameCommon.Const.ActivityConst.CrossServerActivityTypes.Contains(cfg.ActvType) || cfg.CrossServerRank; var destination = cross ? Config.ServerID : 3080; var ack = await sender.CallServiceMsgAsync<cspb.DeployArkActivityAck>(destination, req, 0, 30); receipts.Add(new { cfgId, arkId, destination, start, end, ack }); if (ack == null || ack.errCode != GameCommon.ErrCodeCommon.ErrCodeSuccess || ack.arkActivityDatas.Count == 0 || ack.arkActivityDatas.Any(x => x.deploy != "success")) break; } return Newtonsoft.Json.JsonConvert.SerializeObject(receipts); }))()
```

## 为什么保留真实部署路径

- 同一批固定start=1794583823904、end=1794601823904（毫秒），不是每cfg now；五cfg各生成唯一arkID，避免复用已经退休master实体ID7707474424439504896。
- 分流逐字遵循CrossActivityMgr.Ark.cs现役GM：CrossServerActivityTypes.Contains(cfg.ActvType)||cfg.CrossServerRank，则发本Center Config.ServerID；否则仅发3080。main跨服guard不被绕过，真正跨服部署仍由Center handler→CreateNewServerActivity→NewGlobalActivityNtf下推。
- DeployActivityItemData原生字段是long startTime/endTime、string activityConfigId、List<List<string>> servers；不是秒，也不是客户端缓存。
- 调用的是公开MessageSender.CallServiceMsgAsync<DeployArkActivityAck>(destination,req,callerEntityID:0,timeout:30)，逐项收到原生ACK；原handler仍校验到期、配置存在和重叠部署。它不是新增批量服务接口，也不具备原子事务，部分成功可能存在。
- Center/Game OnDeployArkActivityReq均会对UTC Hour=0/Minute=0/Second=0的endTime减1000ms（源码模式未检查毫秒）。本轮Python换算给定end=2026-11-13T20:30:23.904Z，故不触发该归一化；start=2026-11-13T15:30:23.904Z。仍须实际读回，不只看请求。
- 不能将telnet ok=true当部署成功。表达式记录每cfg/arkID/目的服/起止/ACK，null、错误码、空条目或deploy非success立刻停；保留已成功arkID清单，root按本窗口授权精确清理，不批量删其他人实例或自动重试。

## 必要源码位置

| 位置 | 事实 |
|---|---|
| CenterServer/CenterService.Gm.cs:139 | 现役GM只有cfg/duration/serverIDs，无绝对起止 |
| CenterServer/Module/CrossActivityMgr.Ark.cs:341、385、399、410 | GM实现取now、构造Ark item、原分流规则 |
| 同文件:101、107、123、147、171、258 | 原生handler及到期/重叠校验、午夜归一化、真实创建 |
| ServerCommon/Modules/Network/MessageSender.cs:535 | 公开await调用收ACK；422发送服务消息 |
| ServerCommon/Modules/TelnetModule.cs:68、229、353 | 本地端口公式、imports/程序集引用、切主线程执行 |
| CenterServer/Module/CenterPreloadModule.cs:183 | Center REPL InitScript |
| client/Assets/Scripts/CSShared/Common/Server~/Modules/Model/ArkModel.Activity.cs:16 | DeployActivityItemData字段 |
| GameServer/Modules/ActivityMgr.Ark.cs:118、148、171、311 | Game原Ark请求、跨服转发/guard、重复与时效检查 |

路径除最后共享model外均以C:/x3-project/server为根；仅只读位置，不要求修改。

## 执行后必须取的证据

由root执行并保存五份ACK以及Center/Game日志；再从Game3080真实活动实体、QA32660下发活动数据读回10072106/07/08/09/11的实际实例ID、startTime/endTime、所属服务器，全部等于固定两个long。再真点战令/兑换/每日补给/拼图及返回确认同一期跳转。跨服主活动ACK可能先于Game镜像/客户端通知到达，需等待实际数据而非固定sleep宣称成功；通知/客户端缓存本任务没有改写。若重复guard拒绝或end已过期，应停并报告实际条件，不能弱化生产判断或改时间。

## 当前正式gate的临时启用（仅root执行）

本轮亲读_utils.py:31–40：环境变量DEBUGUTILS_SERVER_DEBUG优先，值1/true/yes/on正式放行；没有环境变量才读取server.enabled。当前工程根.debugutils.json不存在，skill/project/server-topology.json存在，其server服务表、端口公式23000+node_id已配置；不是在缺拓扑情况下绕gate。

可以用Python子进程env仅对这一调用启用，父PowerShell和任何全局文件都不改；**cwd设C:/x3-project**，command-file替换成root已审读的单行文件：

```powershell
python -c 'import os,subprocess,sys; e=os.environ.copy(); e["DEBUGUTILS_SERVER_DEBUG"]="1"; sys.exit(subprocess.call([sys.executable,"C:/x3-project/.agents/skills/DebugUtils/scripts/telnet_eval.py","--host","127.0.0.1","--port","23065","--timeout","180","--command-file",sys.argv[1]],env=e,cwd="C:/x3-project"))' '<root保存的单行UTF8文件>'
```

同样的env包装可先调--command !status，只确认banner/服务身份；部署表达式本身也硬断言Center65/node65/local或dev。本次没有运行任何这些命令。

## ACK与后查字段（亲读源码）

原ACK.arkActivityDatas每项有：id（本次arkID）、activityId（新实体ID字符串）、activityConfigId、status、serverId、deploy。Center生成见CrossActivityMgr.Ark.cs:192–200，Game见ActivityMgr.Ark.cs:232–239。部署表达式同时回传cfgId/arkId/destination/start/end/raw ack，root据此补清理journal。

Center只读回查：ModuleHelper.GetModule<Center.CrossActivityModule>().GetServerActivity(<Center ACK activityId long>)，读取ID/CfgId/StartTime/EndTime/ArkActivityId；该API在CrossActivityMgr.cs:468。

Game3080（telnet端口26080，不是Center23065）只读列举表达式：

```csharp
Newtonsoft.Json.JsonConvert.SerializeObject(ModuleHelper.GetModule<Play.ActivityMgr>().ServerActivities.Where(x => new[] { 10072106, 10072107, 10072108, 10072109, 10072111 }.Contains(x.CfgId)).Select(x => new { x.ID, x.CfgId, x.StartTime, x.EndTime, x.ArkActivityId, x.ServerId, x.OriginSeaArea }).ToArray())
```

这里ServerActivities是ActivityMgr.CenterHostedSingleActv.cs:25的公开只读视图，不改字典；按arkID与请求journal精确关联，防止把他人同cfg实例误认本轮。可用GetServerActivityByArkId(arkId)取本服relay（ActivityMgr.Ark.cs:576），再逐项比较。GetServerActivityByCfgId只取当前正在运行首项（ActivityMgr.cs:204–227），会漏未来start/重复，因此不能单独当五份同窗口取证。

Center实体ID与Game relay实例ID允许不同，必须以arkID和cfg对应；最终Navigation判断的是下发给QA的ActivityData.startTime/endTime，并非ArkID相等。root应将五份真实Game实体及QA32660客户端下发start/end都记入回执。例外清理也沿root授权journal，不要据cfg全服扫删。
