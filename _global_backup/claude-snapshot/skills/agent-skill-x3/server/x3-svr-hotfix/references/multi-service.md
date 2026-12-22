# 多服务类型热更（Center/Map）

> 所属 skill：`server/x3-svr-hotfix`，主文件见 `../SKILL.md`。
> 何时读本文件：用户明确要求更 Center/Map/全服务，或 Step 1 发现 Center/Map 有 diff 且用户确认要生效时。默认不读。
> 门禁唯一真相源是 `hotfix_cli.py state --env <env>` 的输出，本文只讲操作，不复述门禁判定细节。

## 多服务类型热更(仅在用户明确要求时执行)

> ⚠ **本章不是默认流程**。按铁律 6,默认只热更 **PlayService(game 服)**;Map / Center **不碰**。
> 本章只在两种情况下走:①用户明确要求更 Center / Map / 全部服务;②Step 1 发现 Center/Map 有 diff,**提醒**后用户表示要让那部分生效。
> 只要用户没明确要求,即使 diff 落在 Center/Map,也**只更 Play + 加提醒**,不要自行扩范围、更不要为此提问打断流程。

**跨服活动**(推币机 CoinPusher、跨服排行等,跑在 CenterServer)的改动往往**横跨多个服务类型**——这类改动只更 Play 是不生效的,所以 Step 1 的提醒要写清楚,让用户能自己判断要不要加做。用户确认要加做后,按下面逐一覆盖。

### 判断要热更哪些服务(用户确认扩范围后才做)

按**改动文件所属工程目录**判断:

```bash
git -C <x3仓库> diff --name-only C_prev..C_new -- \
  server/GameServer.Hotfix server/MapServer.Hotfix server/CenterServer.Hotfix \
  client/Assets/Scripts/CSSharedHotfix
```

- 文件在 `GameServer.Hotfix/` 或 `CSSharedHotfix/Game/` → 热更 **PlayService**(全服)
- 文件在 `CenterServer.Hotfix/` 或 `CSSharedHotfix/Center/` → 热更 **CenterService**
- 文件在 `MapServer.Hotfix/` 或 `CSSharedHotfix/Map/` → 热更 **MapService**
- 文件在 `CSSharedHotfix/Common/` → **三个服务都受影响**(`server/MakeLink.py` 把它链进全部三个 Hotfix 工程;symlink 不进 git,只 diff `server/` 看不到)
- 例外:改动行全部落在 `#if _CLIENTLOGIC_` 分支内的文件,只让 script_md5 变,服务端行为不变(服务端编译不定义这个宏),不构成热更该服务的理由。落在其 `#else`/`#elif` 分支或 `#if !_CLIENTLOGIC_` 块内的改动是服务端代码,**不适用**此例外(见 `steps-0-2-plan-release.md` 第 7 条)

**配置表(ProtoGen bytes)归谁**:看哪个服务的 Hotfix 代码 `CCfg.I()` 读它。跨服活动配置(如 `CoinPusher`)由 **CenterServer** 读取消费(`grep CCoinPusher server/*.Hotfix/`),所以**配置生效的关键在 Center**——只热更 Play 不热更 Center,配置改动(如怪物血量)不会生效。

> 典型例:推币机怪物血量改动横跨 Center(配置消费 + `CoinPusher/Meta.cs`) 和 Play(`PlayerMeta/Activity/ActivityMeta.cs`、`ServerActivityMeta/CoinPusher/Monster.cs`),两类服务都要热更。

### 各服务的 reload 指令名(关键差异)

`reload` 默认发 `ReloadGameServer`(仅 Play/Game 认)。Center/Map/Kvk 用 **`reload --service {Center,Map,Kvk}`**,默认 **dry-run 只打印 GM payload**,确认无误再加 `--apply` 提交;核验用 **`verify-svc`**(只读,只写 `state.<env>.svc.<Type>`,不碰 Play 的记录):

| 服务 | GM 指令名 | reload 方式 | verify |
| --- | --- | --- | --- |
| PlayService | `ReloadGameServer` | `hotfix_cli.py reload --servers <id>/--all-server` | `verify`/`verify-all`(内置) |
| CenterService | `ReloadCenterServer` | `reload --service Center --md5 <centerMd5> [--apply]`(固定发 61) | `verify-svc --service Center` |
| MapService | `ReloadMapServer` | `reload --service Map --md5 <mapMd5> --servers <Play服号> [--apply]`(试水)/ `--all-server`;`serverIds` 填 **Play 服号**(见下) | `verify-svc --service Map --server <Play服号>` / `--all-server`(覆盖率) |
| KvkMapService | `ReloadKvkServer`(Center 转发) | `reload --service Kvk --md5 <mapMd5> [--apply]`:**发给 Center 61**,由它经 MQ 转发给全部 KVK | `verify-svc --service Kvk`(901~905 单列核) |

源码依据:`CenterServer/Module/CenterPreloadModule.cs:76` `[GMHandler("[程序_热更]ReloadCenterServer")]`;`GameServer/Modules/PlayPreloadModule.cs:91` `ReloadGameServer`;`MapServer.Hotfix/Modules/MapPreloadModule.cs:121` `ReloadMapServer`;`CenterPreloadModule.cs:84` `ReloadKvkServer`。`GmReloadMapServer` 只是 `CenterPreloadModule.cs:87` 转发给 KVK 时拼的内部命令串,不是可直接发的 GM 名。

- **Map/KVK 产物跟 PlayService 释放**:`release --type PlayService --servers all` 一次把 Game+Map 产物都放上主机;`--type MapService`/`KvkMapService` 是空跑(隐患#46)。
- **Map 服号两套**:进程内 `Config.ServerID` 是逻辑服号(= 配对 Play 服号),Loki 标签 `serverid` 是 nodeID(= Play 服号 + 1)。实证:启动日志 `Init: serverID=2880 nodeID=2881`,Loki `serverid="2881"`。所以 GM 的 `serverIds` 填 Play 服号(2840 → Map 2841 reload),Loki 查 Map 用 +1。
- **`ReloadMapServer` + `allServer` 不覆盖 KVK 901~905**,KVK 必须另给 Center 61 发 `ReloadKvkServer`(09-24:Map 全服 gm_id=5577 覆盖 118/119、KVK 0 个;KVK gm_id=5578 后 901~905 全部完成)。
- **审核服 Map 节点 9999 拒收,属预期**:其 `Config.ServerID` = 9998 = `IOS_AUDIT_SERVER_ID`,命中 `MapPreloadModule.cs:124` 早退 `ios audit server can not reload`。Loki 表现:有 `HandleGMServerCmdAsync ReloadMapServer <md5>`,之后无 `Reload Start`(与 Play 9998 相同)。不要补发。
- **md5**:Map 与 KVK 都用 `MapServer.Hotfix` 的 script_md5(KVK 跑的是 Map 进程,Center 原样转发 md5)。

**门禁与 state(`reload --service` 非 Play)**:Center 要求 `release --type CenterService --servers 61 --apply` 已 success 且 `oops-recap --type CenterService` 核过;Map/Kvk 的产物随 `release --type PlayService --servers all` 上机,看 Play 的 release 记录。Map 全服另要求本类型试水 reload 已 `verify-svc` PASS、观察 ≥10 分钟、md5 一致(同灰度铁律;10 分钟从 **Map 自己的试水时刻**单独起算,不沿用 Play 的,被拦时 exit 4 提示里有还需等待的秒数与可重试时刻);Center/Kvk 无试水(单点)。记录全部放 `state.<env>.svc.<ServiceType>.{release,canary_reload,allserver,verify}`(`state` 命令会在末尾按类型各打一行 `[svc]` 摘要;`canary_reload` 只保留**最后一次**试水,Map 试水多个服时只有最后一个有效、全服门禁只认它),**不覆盖** Play 的 `release/canary_reload/verify/observe`(隐患 #30);新一轮 `plan` 一并清空。reload 同时写 `_plan_history`(带 `service_type`)与单服 `_reload_notes`,`c-prev --type <Center|Map|Kvk>` 能据此解释这些 reload。

下面是**手工后备**(工具不可用时;日常用上面的 `reload --service`),复用 hotfix_cli 的 headers/gateway:

```python
import hotfix_cli as h, json
gw=h.IGAME_GATEWAY['gold']; headers=h.igame_headers('gold')
# Center: cmd='ReloadCenterServer', md5=centerMd5, serverIds='61'
# Map 单服: cmd='ReloadMapServer', md5=mapMd5, serverIds='<Play服号>'   Map 全服: 去掉 serverIds,加 'allServer': True
# KVK:     cmd='ReloadKvkServer', md5=mapMd5, serverIds='61'
gm={'cmd':cmd,'args':[md5],'playerIds':'','serverIds':server_ids}
r=h.curl_json(f'{gw}/ark/gm-operate/add', headers=headers,
    body={'operateType':3,'remark':'<目的>','gmCommand':[json.dumps(gm)]})
# 无直接权限时同样进审批队列,让有权限的人审批 gm_id;放弃的用 recall/{id} 撤回
```

### 每个服务有独立 script_md5

Game/Map/Center 各一份 script_md5,**不能混用**(混用报 `not match`)。

**取值同样优先走 Step 3 路径 A** —— 构建日志一次把三份全打出来,一条命令拿齐:

```text
[md5-info] CenterServer.Hotfix {"script_md5": "589eee89cc49435f34535cb9b7926d77", ...}
[md5-info] MapServer.Hotfix    {"script_md5": "d32de1292bc5fa6828a37d5f224631f2", ...}
[md5-info] GameServer.Hotfix   {"script_md5": "3810478cf19afb6be97b2d5e65326840", ...}
```

这比钉钉通知可靠:通知可能**单个服务的值发错**(隐患#31 实测过 Game 对而 Center 错),而这三份在构建日志里**同源同批**输出,不存在单份走样。

reload 被拒时的处置**按 #31 的两个分支走**:取自路径 A 的 md5 报 `not match` 是**主机产物漂移**,不要用 B 重发;取自通知/路径 B、C 的才用 B(程序提取,勿肉眼抄)。

Map/KVK 报 `not match` 时先核本轮释放是不是 `--type PlayService`:用 `--type MapService` 释放是空跑,主机上仍是旧产物(隐患#46,09-23 2401 实测)。

### Center 单点特性

Center 通常**只有 1 台主机(gs005)、1 个服(61)**:`release --type CenterService --servers 61` = 全部 Center 释放,无"部分主机"问题;试水 reload 61 成功即等于 Center 全部完成,全服阶段不用再动 Center。

### Map 手动验证(`verify-svc` 已内置下面的逻辑:期望集−实际集覆盖率、审核服 9999 豁免、KVK 901~905 单列、`level` 标签报错对比、反引号 LogQL;以下为手工查 Loki 时的口径。`verify-all` 写死 PlayService,`verify`/`observe-gate` 会改写本轮 Play 的 state 记录,见隐患 #30)

- **LogQL 正则只要含反斜杠(`\b`、`\[`、`\*`)就用反引号原始串**:双引号写 `"(?i)\\berror\\b|exception"` 或 `"reload\\["` 会返回空或报 invalid char escape,看起来像 0 命中(09-24 实测:反引号 `` `(?i)\berror\b|exception` `` 在 Map 上命中 3 条,双引号两种写法都为空)。拿到空结果先用一个必然命中的正向对照确认查询本身有效,再下"无"的结论。
- **单服**:`{env="prod",module="MapService",serverid="<Play服号+1>"} |~ "Reload Start|Reload Finished"`,核 `scriptMd5=<mapMd5>`、`reloadTest=False`、Finished usedTime。行查询带 `serverid` 标签正常可用。
- **全服覆盖率用期望集做差集,不用"近 N 分钟 Reload Finished 计数"**:窗口会切掉早完成的服(09-24 实测 12m 窗口 112、30m 窗口 118)。期望集 = 当前 Run 的 PlayService 服号 + 1(`apps --env gold --type MapService` 也可直接列出),去掉审核服 9999;实际集 = 从全服提交时刻起 `sum by (serverid)(count_over_time({env="prod",module="MapService"} |= "scriptMd5=<mapMd5>" [<覆盖提交时刻的窗口>]))` 的 serverid。差集只剩 9999 才算全覆盖。KVK 901~905 单独核(不在 `allServer` 范围内)。
- **判报错用 `level` 流标签,不用正文正则**:`{env="prod",module="MapService",level=~"error|warn|warning"}`(与 Play 侧 CLI `hotfix_cli.py` 口径一致)。正文正则 `(?i)error|exception` 会误报——09-24 09:30~11:30 命中 110 条,全是 info 级业务日志(`CreateTroopAsync Error: Player already in rally troop` 等)。
- **reload 后预期底噪**:同窗口 `level="error"` 0 条;warn 117 条,全是 `Thread[N:] maybe too busy, cur tick usedTime: N ms`(97 服,每服 1~2 条),集中在全服 reload 那几分钟,属 STW 尖峰,不是故障(2026-10-28 gold 复核:56 服各 1 条,均在该服 Reload Finished 后 40s 内)。`verify-svc` / `observe-gate` 已经通过 `HOTFIX_NOISE` 过滤它(用户 2026-10-28 裁定);手工查 Loki 时过滤写 `|= "maybe too busy"`(原文中间有 `[N:]`,`"Thread maybe too busy"` 匹配不上)。

