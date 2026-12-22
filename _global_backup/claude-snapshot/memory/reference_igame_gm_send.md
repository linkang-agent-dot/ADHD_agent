---
name: reference_igame_gm_send
description: iGame GM 命令下发 skill(igame-gm-send) 的链路、鉴权双文件坑与刷新法；含查活动线上实际开关时间(activity/config_list/getList)与提单后核 responses 下发结果、BaseActvID 互斥 1017011
metadata: 
  node_type: memory
  type: reference
  originSessionId: 392dacb5-9dc0-4a3b-aa91-dda965852581
  modified: 2026-07-24T07:55:15.341Z
---

iGame 后台发 GM 指令走 skill `igame-gm-send`，脚本 `C:\Users\linkang\.claude\skills\igame-gm-send\scripts\send_gm.py`。

**链路**：脚本拼 `{server_ids, cmd, players, args}` **纯JSON**(不追任何尾随字符)→ POST `ark/gm-operate/add` 网关。dev(默认)=`ms-inner-gateway-dev.tap4fun.com`，beta=`ms-inner-gateway-qa`。鉴权 header = `Bearer <token>` + `clientid`，默认 gameid=1090 regionid=201。

**✅✅✅ 给玩家发 GM 的正确请求格式(2026-06-25 用户在 iGame UI 验证 + 脚本 API 复现 errCode0·已彻底跑通)**：
- **根因纠正**：之前「operateType=3 自由文本路由到 server 100、必须走 operateType=1 预配置」的判断**是错的**。真因=**字段名/类型写错了**：旧 send_gm.py 用 `server_ids`(数组)+`players`(数组)→网关识别不了→才落到 server 100。**改成正确字段名后 operateType=3 自由文本直接通**。
- **🟢 正确格式(operateType=3 自由文本，最省事)**：`gm-operate/add` 体 = `{"operateType":3,"gmCommand":["<内层JSON>"]}`，**内层 JSON** =
  `{"serverIds":"3080","cmd":"addactivityscore","playerIds":"27877","args":["<活动雪花id>","<分值>"]}`
  - **`serverIds`=字符串**(不是 server_ids 数组) / **`playerIds`=字符串**(多个逗号隔,不是 players 数组) / `cmd`=GM名(大小写均可,服务端 lower+补gm前缀) / `args`=字符串数组 / **绝不要尾随 `；`**(；是 iGame UI 的命令分隔符;走 API 加 ； 会让 ArkModule.Gm.cs:20 JsonConvert 抛 "Additional text" 静默失败,实测带；returnInfo=None/不加分)。
  - 成功判据=`/gm-operate/detail?id=<opid>` 的 `returnInfo=[{"uid":27877,...,"errCode":0}]`(uid=玩家号、errCode0)。错字段时 returnInfo 会是 `uid:100 "entity is not existed"`(服务器级)。
- **🟢 另一条路(operateType=1 预配置操作，iGame UI 走的)**：`{"operateType":1,"players":[{"serverId":3080,"playerId":27877}],"contents":[{"gmConfigId":3023,"params":"<JSON>"}]}`。gmConfigId 来自 `GET /ark/gm-config/all`(211个固定操作)：**3023=增加进度积分(activityid+score=GMAddActivityScore)** / 2975=VIP等级 / 2990=远程执行客户端gm / 3031=建筑折扣积分 / 3039=回忆积分。⚠️type=1 的 params 请求编码没完全试出(列表会把参数名当值、字符串400)——**但 type=3 已通,不需要它**,留记备查。
- **底层 GM cmd = `GMAddActivityScore(活动id 分值)`**(`ActivityMeta.Gm.cs:292`),活动id 必须是**运行时雪花号**(非配置号102243)。⚠️🔴**雪花号每服不同(2026-06-29 prod实证:102243 跨55服=55个distinct雪花)**——每服各自创建活动实例时生成,`7655210947394404352` 只是本地3080那一台。**批量给多服加分必须按服各取各的雪花**(从 iGame `activity/list` cfg=102243 的 responses[].activityId 按 serverId 提取),55服用同一个雪花=54服加错/加不上。
- **🔧 已固化工具(2026-06-25)**：
  - `~/.claude/skills/igame-gm-send/scripts/send_gm.py` 已修成正确格式(serverIds/playerIds字符串、无；),单条:`--server 3080 --players 27877 --cmd addactivityscore --args "<雪花id>,<分>"`。
  - **批量加分 `~/.claude/skills/igame-gm-send/scripts/batch_add_score.py`**：`--csv <服,玩家,活动雪花id,分>` / `--rows "3080,27877,<id>,500;..."` / 单条;逐条发+自动 detail 核 errCode0;`--dry-run` 预览。实测通(op749 errCode0)。**批量加BP分给名单直接喂这个**。

**🗓️ 世界杯竞猜结算工作流(周末·每比赛日·用户定 2026-06-25)**：① **ai-to-sql** 查购买了**指定订单(竞猜礼包)**的玩家名单(订单→user_id);② 这批玩家=猜中/参与者 → 给世界杯BP(活动雪花号7655210947394404352)加分;③ **🔴用户要求=只生成 GM 命令/名单给他审,别直接部署执行**(遵 [[feedback_production_ops_announce_first]])。**生成器=`~/.claude/skills/igame-gm-send/scripts/gen_gm_commands.py`**(`--players "a,b" 或 --players-file <ai-to-sql导出列> --server 3080 --activity <雪花id> --score 600 --out <txt>`)→ 出审核 txt(含汇总+batch csv+每人gmCommand JSON+确认后运行命令,**不调网关不加分**);用户审完无误才用 `batch_add_score.py --csv` 真发。样例 txt=`C:\Users\linkang\世界杯BP结算_GM命令_样例.txt`。AI-to-SQL skill 见 [[reference_ai_to_sql]]。
- **🔧 iGame↔本地同实例**：本地起的 sid-3080 进程注册进共享 etcd(172.20.90.151),iGame dev 的"3080"=同一台(玩家详情 name/level/vip 与本地库一致、ServerActivity 雪花id 全对得上)。所以本地 telnet 加的分、iGame 查得到。
- **⚠️雪花activityId 别认错(本会话踩)**：iGame 部署的活动运行时 id 是雪花号,同节日多模块易混——世界杯开箱101516=`7655210933718089728` / 世界杯BP102243=`7655210947394404352` / 深海BP102244=`7655146621669212160`。查权威映射=连本地库 `gs_game_3080.ServerActivity` 看 `_id↔cfgId`,或玩家库 `ServerPlayer.activity.activityDict` 看 `key↔cfgID↔progressScore`(pymongo 直连 172.20.90.151:27017)。

**✅✅ 不登号验证 GM 真实执行结果(2026-06-25 发现·强力诊断)**：iGame `add` 只返 success+操作id(如711-716),真执行结果**异步**。用 **`GET .../ark/gm-operate/detail?id=<操作id>`** 查每服执行详情:`data.contents[].returnInfo` = `[{"uid":..,"gmResult":"..","errCode":..}]`(JSON字符串)。`returnInfo` 空 `[]`=没产生结果(玩家没找到/没绑);有 errCode!=0 =执行失败原因。配套 `/ark/gm-operate/getProcess?id=<id>`(查审批/流程状态)。同 auth header。**这是判 GM 到底生没生效的权威途径,取代登号肉眼看**。脚本片段见本会话(urllib GET + Bearer header)。
- 实证对照(同发 GMAddActivityScore 给玩家加分):①只带 `players`(无playerIds)→ returnInfo `[{"uid":100,"gmResult":"entity is not existed","errCode":21}]`=跑成**服务器级**(uid=100是服务器实体)、玩家没绑;②带 `playerIds:"27877"`→ returnInfo `[]`=进了玩家分支但 `GetPlayerByUidAsync(27877)` 查无此人。

**🔴 玩家用 `basic.uid`(账号uid)解析,别传角色/playerID(2026-06-25)**：服务端 `ArkModule.Gm.cs` 对每个 uid 走 `PlayerMgr.GetPlayerByUidAsync(uid)`→`GetPlayerByUIDAsync` 拿 **`basic.uid`** 去 DB 查(`PlayerMgr.cs:460 Eq("basic.uid",uid)`,从DB加载·与在线无关)。**playerIds 里填的必须是账号 uid**;若误填角色ID/playerID(DB `_id`),查 basic.uid 命中不到→返 0→player null→returnInfo 空、静默不加。"玩家在游戏里、活动也在,但 iGame GM 加不上且 detail 返空"=典型传错 id 类型(或 server_ids 路由到的节点没这玩家)。

**🔴🔴 玩家 GM 必须带 `playerIds` 字段(2026-06-25 实证·send_gm.py 原 bug)**：服务端 `ArkGMModel.cs:6` 把玩家字段 `uids` 绑定 JSON 属性 **`playerIds`(逗号分隔字符串)**;`ArkModule.Gm.cs` 只有 `gmModel.uids` 非空才走 `foreach uid → HandlePlayerGMAsync(player,...)` 按玩家执行,空了就走服务器级分支、**玩家 GM 根本不落到玩家身上(静默不执行,网关仍 success)**。原 `send_gm.py` 只发 `players`(int数组)、不发 `playerIds` → `uids` 永远空 → **所有"给玩家"的 GM 实际都没作用到玩家**。判定法:游戏内 GM 能加分/生效、但 iGame 同命令不生效 = 玩家没绑上。**修=gm_line 同时带 `playerIds`(字符串,服务端真读)+`players`(兼容网关)**(已改脚本)。`server_ids` 供网关路由、`cmd`/`args` 服务端读、`playerIds` 服务端绑玩家——四个都要对。

**🐛 尾随 `；` bug(2026-06-25 修)**：旧脚本/旧 SKILL.md 在 gm JSON 末尾强补全角 `；`。服务端 `ArkModule.Gm.cs:20` 用 `JsonConvert.DeserializeObject` 严格解析整条 body，遇尾随 `；` 抛 `Additional text encountered after finished reading JSON content: ；` → **GM 静默不执行，但网关仍返回 `success:true`**(网关只登记不校验游戏侧解析)。已删 `send_gm.py` 补尾逻辑 + 纠正 SKILL.md。**通用教训**：iGame 网关 `success:true` 只代表「已登记」，真执行结果/报错**异步回 iGame 后台**，下发后必须查后台 GM 结果/登号/查数仓核实，别凭网关 success 判生效。GM 给玩家加积分的完整链路+雪花id两步法+时间窗gate见 [[reference_x3_score_activity]] 「GM 给玩家加 BP/活动积分」段。

**🔴 prod GM 走审批队列（2026-07-24 实证，别当"没执行/没路由"）**：prod webgw-cn 的 `gm-operate/add`(operateType=3)提交后 `success:true`+返 op id，但 **detail 的 serverId/playerId/returnInfo 一开始全 null**——**不是路由失败，是 prod GM 要人审批**（status2待审→审批→执行）。审批+执行后再查 detail，returnInfo 才出真结果（实测等一阵后 3731 returnInfo 出 `errCode0`+活动信息）。**判定**：prod GM 提交后 returnInfo null≠失败，先等审批放行再复查 detail；别像 dev/beta(ms-inner-gateway 即时执行)那样立刻判死。

**🔴 下线「服务器活动」两条 GM 的选择（2026-07-24 冠军之路案）**：
- `GMRemoveServerActivityByCfgId <cfgId>`(按配置号)：内部先 `CActvOnline.I(cfgId)`——**cfg 为 null(即 IsOn=0 被导表过滤)时直接返 "config not found" 啥也不删**。所以**下 IsOn=0 活动的残留实例它无效**（"下活动GM没生效"的真因之一）。
- `ForceRemoveServerActivity <activityId>`(按**运行时雪花 id** 强删,GMForceRemoveServerActivity@ActivityMgr.Ark.cs:366)：`DeleteActivity(activityId)`+entity 兜底，**绕过 cfg 查找**→ IsOn=0/cfg=null 的残留实例也能删。操作对象=服务器(不带 playerIds)。**下已 IsOn=0 的活动残留必用它**。
- **拿雪花 activityId**：`GMPrintServerActivityByCfgId <cfgId>` 的 returnInfo（读 `mCid2Ids[cfgId]`，**不查 cfg→IsOn=0 也能列出实例雪花 id**；输出 `cfgId=,count=N` + `id:<雪花> cfg: start: end:`）。⚠️**每服雪花不同**，要逐服 GMPrint(各自审批)。🟢🟢**纠正(2026-09-08)：每服活动雪花 id 数仓能直接拿到——查 `v1090.ods_user_activity.activity_id`**（原说法"数仓拿不到"只对 `ods_user_asset` 成立，那张表 activity_id 整列为空）。取法＝
`SELECT activity_id,count(*),count(DISTINCT user_id),min(created_at) FROM v1090.ods_user_activity WHERE partition_date='<D0>' AND server_id='<服>' AND activity_type='5' GROUP BY 1 ORDER BY 2 DESC`
（BP 类 activity_type=5，首行时间＝活动开服时刻，取流量最大那个）。**两条自检必做**：①同一 SQL 打在已知雪花的服上要能命中已知值；②同批部署的雪花号**按服号等差**（2026-09-04 周年福箱 BP 实测：每 10 号服 +2,621,440，45/46 段吻合），外推值与数仓命中值一致才敢用。2026-09-08 靠这套补出清单里缺的 2600 服 = `7681283348670447617`，无需 GMPrint/Mongo。
**旧说法（保留备查）**：ods_user_asset 消耗日志拿不到雪花(2026-07-24 全字段实证:ods_user_asset 只有 `reason_sub_id={contentId}_{option}` 如"3_1"、asset/change_count，**无 activity 实例 id 字段**)；雪花只能 GMPrint 或 prod Mongo ServerActivity._id。

**🟢 GMReduceItems 批量扣道具/资源（res+item 通吃·2026-07-24 冠军之路案实证）**：
- **一条命令扣多资产**：`GMReduceItems(string itemInfoStr)`@`StorageMeta.cs:1592`，args=**单个字符串** `"cfgid,量;cfgid,量;..."`（逗号分隔 id/量、分号分隔多资产）。iGame operateType=3 时 **cmd=`reduceitems`（无需gm前缀，服务端补）、args 数组必须是单元素 `[itemInfoStr]`**（含逗号分号不能被拆散——send_gm.py 的 `--args` 按逗号拆会毁掉它，故批量扣走专用脚本）。
- **res 和 item 都能扣**：内部 `ReduceItem`@`StorageMeta.cs:1099` 对 `IsResType(cfg.Type)` 走 `ResMeta.TryUseRes`、否则走 storage——所以钻石1002/金币1001/阅历1008/金属55101/行动57003（res）+ 美酒7001（item）用**同一条 GMReduceItems + 各自 item cfgid** 一把扣。判 cfg 存在只看 `CItem.I(cfgid)!=null`（能邮件发的道具都在 CItem 里）。
- **仍 floor 到 0 扣不到负数**（`Math.Min(num,余额)`），缺口写掉——要欠账仍走 DebtRecycle。**GM vs DebtRecycle 的取舍=能否接受写掉缺口**：冠军之路 554 人扣回，实扣≈93%、写掉 813,318 钻值≈$1,627（123 人扣不满）→ 用户选 GM 接受写掉（换掉 DebtRecycle 导表热更 + 本地 appliedCount=0 的不确定性）。
- 🔴**GM+DebtRecycle 混合兜底时,DebtRecycle 缺口必须用「GM 实扣量」重算,不能用快照余额(2026-07-24 冠军之路实证)**：混合方案=GM扣主体+DebtRecycle兜GM扣不满的缺口。缺口若按**下发前快照余额**算(缺口=应扣−快照余额)会失准——快照到GM执行之间玩家余额变了(多数人涨),GM实扣≠快照预测(如钻石快照预测实扣4.74M、实际扣4.85M)→按快照缺口(396,195)热更DebtRecycle会**比真实剩余(应扣−实扣=291,550)多扣~10万钻/超出玩家实际消耗**。**正确=GM执行完后,从 `gm-operate/detail` 逐玩家逐资产解析实扣量,真实缺口=应扣−GM实扣,据此重生成DebtRecycle**(GM实扣是定值→顺序无关、精确)。教训:任何"先A扣一部分、B兜剩余"的两段扣,B的量要用A的**实际结果**倒推,不能用A执行前的预估。
- 🔧**已固化批量工具**=`~/.claude/skills/igame-gm-send/scripts/batch_reduce_items.py`（`--batch <[{server,uid,args}]json> --env prod`，默认 dry-run/`--send` 真发/`--limit 1` 金丝雀/`--opout` 存 op id 供 detail 复查）。扣回批次生成=解析**已发补偿 CSV**（`[cfgid*量]`→`cfgid,量;`）当权威扣回源（扣回严格=发出去的，别重算数仓）；floor 账（gross/实扣/写掉）用余额快照 `dl_active_user_asset_balance_d` 逐资产算。
- ⚠️**prod GM 每条一个待审单**：554 人=554 个 op 各自待审、要人在 iGame 放行——审批量大时这是 GM 相对 DebtRecycle（一次导表零审批单）的主要成本，批量扣回前先确认放行方式。
- ✅**核验真扣**：放行执行后 `gm-operate/detail?id=<opid>` 的 `returnInfo[0].gmResult` 直接给每资产 `itemCfgID:X oldCount:N -> curCount:M`（扣了 N-M）或 `oldCount:0 -> removeNum:0`（无货可扣=floor,缺口留 DebtRecycle 兜）；`errCode:0`+curCount<oldCount=真扣成功。冠军之路 554 抽样全 errCode0(如金币18,292,619→17,842,619)=**GM 已执行完、玩家余额已扣**。全量核验脚本 `scratchpad/sweep_detail.py`(遍历 reclaim_ops.json 的opid,解析gmResult汇总实扣;554条prod detail顺序查很慢需后台跑)。

**🔴 批量扣回玩家道具（错发追回/bug回收）用 DebtRecycle 配置表 or GM（2026-07-24 冠军之路案）**：
- **GM `GMReduceItems`/`additem负数`扣不到负数**（`Math.Min(num,现有)`停0），已花掉的追不回。**要追回（含扣成负数/欠账）走配置表 `gdconfig/tsv/DebtRecycle__DebtRecycle.tsv`**（专门"客服/运营批量扣回道具事故处理表"）；能接受写掉缺口则直接 GM 批量（见上条，省掉导表热更）。
- **表结构**（5列）：`ID(从1391001递增避开现有段) / PlayerID(玩家UID) / ServerID(必填) / AssetList(CEffect[]) / VersionID(全workbook全局递增·同批一致)`。**AssetList 格式** = `[{"ID":cfgid,"Val":扣量,"Arg1":品质0}]`（多道具塞数组；tsv 里 JSON cell 走 CSV 标准引号=整体`"`包+内部`"`翻倍，csv.writer QUOTE_MINIMAL 自动处理，参照 CoinPusher 表紧凑无空格 JSON）。
- **触发（自动·无需服务器手动指令）**：玩家登录 `DebtRecycleMeta.OnLogin→ApplyConfig`——抽本玩家 (PlayerID,ServerID) 匹配且 `VersionID>lastAppliedVersion` 的行，AssetList 累加进 `debts` 欠账、水印推进，**幂等**（已应用 VersionID 跳过）；够扣即扣、不够记欠账从未来同道具获得里抵扣=能"扣成负数"。
- **流程**：改 tsv 追加行(X3 就单文件 `DebtRecycle__DebtRecycle.tsv`,非每批建 tab)→commit→导表→dev→qa→master→prod 热更→玩家下次登录自动扣。注释里"新建tab/@服务器同学执行指令"是 P2/XLSX 时代或"(允许负数)"特殊变体,X3 默认 OnLogin 自动。
- **X3 首用批次=VersionID 1**(2026-07-24 前表空)。
- **欠账代码路径**(`DebtRecycleMeta.cs`)：`ApplyConfig`→`AddDebts`→立即 `TryRecycleFromExistingAssets`(扫当前库存,资源走 `resMeta.TryUseRes`/物品走 `ReduceItemByID`,扣 `Math.Min(现有,欠)`,余额→0)→扣不完余额留 `Data.debts`(嵌 ServerPlayer.debtRecycle 字段)→未来玩家获得同道具时 `Deduct/DeductFromIncoming` 抵扣。品质 Arg1:资源类(IsResType)itemId=cfgId 忽略品质;有品质槽位类走 `NewItemID(cfgId,quality)`。
- **判「GM 还是 DebtRecycle 扣」= 查玩家当前余额 vs 要扣量（2026-07-24 实测法）**：`ods_user_asset` 每条带 `balance`（变动后余额），取每人每资产 `row_number() OVER(PARTITION BY server,user,asset ORDER BY created_at DESC)=1` 的最新一条=当前余额；跟要扣量比。**多数人 balance<要扣量（已花掉）→ GM 扣到 0 为止追不回、缺口大 → 必须走 DebtRecycle 欠账**；绝大多数人余额充足才用 GM。冠军之路案实测:钻石263/391、金币305/486、阅历255/378 都是「不足」(6-7成已花)→定用 DebtRecycle。
- **测试/核账 GM(player-scope `!gm @uid`,本地服直接可用)**：`GMApplyConfig`(**强制重读配置应用,不用等客户端登录**·测试神器) / `GMQueryDebt`(查当前欠账+lastAppliedVersion) / `GMAddDebt cfgId num [品质]`(手动加欠账,不经配置,测debt机制) / `GMClearDebt [itemId=0全清]`。本地 3080 实测 GMQueryDebt 可用=代码含 DebtRecycle。

**🌐 iGame 环境↔网关↔auth 映射（2026-06-27 用于活动部署 igame-activity-deploy）**：
- **dev**：UI `igame-dev.tap4fun.com` / 网关 `ms-inner-gateway-dev.tap4fun.com` / auth=`.igame-auth.json`（igame-activity-deploy 默认）。`activity/submit` 实测通(推 102920→1970 返单号)。
- **beta/qa**：UI `igame-qa.tap4fun.com` / 网关 `ms-inner-gateway-qa.tap4fun.com` / auth=`.igame-credentials.json`（test-env-prepare-x3 的 igame_activity.py 默认）。
- **prod/正式**：UI `igame.tap4fun.com` / 网关 **`webgw-cn.tap4fun.com`**（≠ms-inner-gateway!）/ auth=`.igame-auth.json`。2026-06-27实测prod query OK(342活动)。
- 🛠️**官方批量部署 skill=`igame-x3-activity-deploy`**(git `https://git.tap4fun.com/skills/x3/igame-x3-activity-deploy`,作者龚亮;已装到`~/.claude/skills/igame-x3-activity-deploy/`,核心=单文件`submit-cross-server.js` node无依赖)。`--env prod`(webgw-cn/.igame-auth.json)/`--env dev`(ms-inner-gateway-dev/.igame-auth-dev.json);`--file <payloads.json> --dry-run`预览/不加--dry-run真发/`--offline --ids a,b`下线;**默认自动聚合**同cfg+同时间多组到1活动ID。payload=数组,时间UTC毫秒(Date.UTC),servers二维字符串`[["1970"]]`,acrossServer 1=跨服/0=单服。**⚠️生产免审批,submit即对玩家可见→必先dry-run+单组试**。**此工具也不带customParam**(竞猜推它=空壳)。
- ⚠️**prod token ≠ dev token,互不通用**:dev的`.igame-auth.json`token打prod webgw-cn返401请登录。prod token取法=登 igame.tap4fun.com(企微扫码)→F12 Console `copy(JSON.stringify({token:localStorage.getItem('ark_token'),clientId:localStorage.getItem('ark_clientId')||''}))`→写回`.igame-auth.json`(先备份dev到`.devbak`)。
- 📌 auth 文件各自过期不通用：`.igame-auth.json`(随用途装dev或prod token) / `.igame-auth-dev.json`(igame-x3-activity-deploy的dev用) / `.igame-credentials.json`(beta/qa)。
- ✅**活动submit权限(2026-06-27实测)**：林康账号 prod + beta **都有submit权限**(prod 13731/13732、beta 10500 均成功)。
- 🐛**「没有权限」假象根因=auth文件缺 gameId/regionId(强力坑)**：`.igame-credentials.json` 原本只有 token+clientId 两个字段,而 submit-cross-server.js 直接读 `auth.gameId`/`auth.regionId`(无默认)→header发出 `gameid:undefined/regionid:undefined`→网关返 **HTTP200 `没有权限`(ark_error_10018)**(不是真没权限!)。补上 `"gameId":"1090","regionId":"201"` 即成功。**判定:submit返『没有权限』先查auth文件四字段(token/clientId/gameId/regionId)齐不齐,别急着怀疑权限/网关**。(query没报错是因查询代码带了默认1090。)
- 🔑**JWT `systemId` ↔ 环境/权限(解token payload可见)**：林康三token都是 employeeId 1957 但 systemId 不同——**101=prod(能写)** / **44=beta-qa(只读·submit没权限)** / **7=dev**。「submit 返『没有权限』而非401」= token 有效但 systemId/scope 不对(不是真没权限就是 token 串环境/旧)。**修=去对应环境UI(如 igame-qa.tap4fun.com)重新登录取该会话token**(F12 Console取ark_token,或真点一次部署 Copy as cURL 拿网关+写token一次到位),写回对应auth文件。别假设一个环境的token能写另一个环境。
- 🔧**已给 submit-cross-server.js 加 beta 环境**(本地)：`beta:{host:ms-inner-gateway-qa,ui:igame-qa,auth:.igame-credentials.json}`。但林康beta无写权限,加了也submit不了(留着以后有权限的人用)。脚本ENV_TAG有显示bug:beta会标成🟢DEV(实际打对了qa网关,无害)。
- 🔑**API 发 customParam 的法子(2026-06-27敲定)**：customParam = **JSON 字符串**(读回13732实测 type=str,值`'{"packIdA":894390,"packIdB":894080}'`)。submit-cross-server.js **不用改**——它 `JSON.stringify([p])` 发整个payload对象,只要 payload JSON 里加 `"customParam":"{\"packIdA\":xxx,\"packIdB\":yyy}"` 字段就一起发;配 `--no-aggregate` 防聚合。✅**API发customParam已实证落iGame(2026-06-27)**:beta推102922到220返id10500,读回`/ark/activity/list`其`customParam`=`{"packIdA":894071,"packIdB":894271}`原样落库。⚠️但**iGame记录里customParam落对≠服务端真建出活动**:10500的responses[].deploy=`"failed"`/activityId=`""`(因220在master无竞猜配置,详见[[reference_x3_kadmin_deploy]]);判活动真生效要看 deploy字段/Mongo ServerActivity,别只看activity/list有customParam。

**鉴权双文件坑（重要）**：
- skill 默认读 `C:\Users\linkang\.igame-auth.json`；另有 `C:\Users\linkang\.igame-auth-dev.json`（结构略不同，含 `version`）。两套 token **各自独立、各自过期**，别假设一个有效另一个就有效。
- token 是 JWT，有效期约 15 天。过期时网关返回 `{"success":false,"code":"401","message":"请登录"}`（GBK 乱码显示）。
- 刷新：让用户从 iGame 后台贴新 `token` + `clientId`，写回**默认文件** `.igame-auth.json` 的对应字段（保留 gameId/regionId），之后默认路径即可用、无需 `--auth-file`。
- 验有效期：解 JWT payload 的 `exp`（base64url，注意补 `=` padding）。

**链路探针（不改游戏状态验通断）**：用不存在的 cmd 如 `__probe_noop__` 发一条，网关只登记不执行任何 GM。返回 `success:true`=链路+鉴权全通；`401`=token 过期。
```
python C:/Users/linkang/.claude/skills/igame-gm-send/scripts/send_gm.py --server 402 --cmd __probe_noop__ --args "" --env dev
```

**常用**：加 10 万钻石 `--server 402 --players 123456 --cmd paddassets --args 11151001,100000`；multicmd `--cmd multicmd --args d2`；全服指令不填 `--players`。生产风险指令(删号/清档/重置)先跟用户确认。

相关：[[reference_jira]]

## ☠ iGame GM 单的 `cmd` = 代码方法名**去 `GM` 前缀 + 全小写**（2026-09-11 被用户纠正两次）

代码里叫 `GMForceRemoveServerActivity` / `GMPrintServerActivityByCfgId`，
**提单时 `cmd` 要写 `forceremoveserveractivity` / `printserveractivitybycfgid`**。
直接抄代码里的大写驼峰名匹配不上，整批单白提、白占审批队列。

    {"serverIds": "1350", "cmd": "forceremoveserveractivity", "playerIds": "", "args": ["7681290224585408516"]}

## ☠ `playerIds` 填不填，看那个 GM 方法**定义在哪个类**

| 方法所在 | 作用域 | `playerIds` |
|---|---|---|
| `ActivityMeta`（如 `GMRemoveServerActivityByCfgId`、`GMPrintServerActivityByCfgId`） | player-scope，telnet 要 `!gm @<uid> …` | **必填**，每服取一个活跃 uid |
| `ActivityMgr`（Module，如 `GMForceRemoveServerActivity` @ `ActivityMgr.Ark.cs:366`） | server-scope | **留空 `""`** |

判据 = 去代码里看方法挂在 `XxxMeta` 还是 `XxxMgr/XxxModule` 上。

## 🔴 删活动实例：按 cfgId 删 vs 按雪花 id 删，选错会误删

| GM | 参数 | 行为 |
|---|---|---|
| `removeserveractivitybycfgid` | cfgId | 删该 cfg 在该服的**全部实例** —— 同 cfg 多实例时会把要保留的一起删掉 |
| **`forceremoveserveractivity`** | **雪花 activityId** | 精确删一个实例 ✅ 多实例场景只能用它 |

雪花 id 从数仓拿（见 [[reference_x3_datain_asset_query]]「数仓能直接查活动实例的雪花 activityId」）。

## prod GM 的实际成本（2026-09-11 实测）
`success:true` 只是**登记进审批队列**（返回 `data.id` = 操作 id），不是执行完。
**连只读的 print 都要人审**，29 个可审批人。所以：
- 批量操作前先算清条数（雪花 id 每服不同，没法一条命令覆盖多服）
- **先发 1 条金丝雀验 cmd 名/参数格式**，通了再发余量 —— 名字错一个字，整批作废重来
- 能用数仓替代的查询类 GM 一律别提（省掉的是整轮审批）

## ☠ GM `cmd` 要**小写、不带 `gm` 前缀**（2026-09-11 用户纠正）
服务端会自己 lower + 补 `gm` 前缀，所以写 `removeserveractivitybycfgid`，**不要**写 `GMRemoveServerActivityByCfgId`。

## ★ 查活动实例雪花 id：走数仓，别发 192 条 print GM（2026-09-11）
`iceberg.v1090.ods_user_activity` 就有 `activity_id`（雪花）+ `server_id` + `activity_start_time/end_time`，
**`attribute1` 是 JSON**：`{"activityCfgID":100702}` ⇒ 用 `json_extract_scalar(attribute1,'$.activityCfgID')` 过滤：
```sql
SELECT server_id, activity_id, min(activity_start_time) st, max(activity_end_time) et, count(*) n
FROM iceberg.v1090.ods_user_activity
WHERE partition_date >= '<日期>' AND json_extract_scalar(attribute1,'$.activityCfgID') = '<cfgId>'
GROUP BY server_id, activity_id
```
- **跨服活动全服共用同一个 `activity_id`**（Center 统一创建）⇒ 100702 实测 117 个服只有 1 个雪花，
  删它**一条 `removeserveractivitybycfgid` 就够**（该 GM 内部识别跨服、转发 Center 下推各服），不必逐服发。
- ⚠️ `removeserveractivitybycfgid` 定义在 `ActivityMeta.Gm.cs`（**player-scope**）⇒ **`playerIds` 不能留空**，
  空了会掉进服务器级分支、返回 `uid:100 entity is not existed`。要 server-scope 的只有
  `forceremoveserveractivity <雪花id>`（`ActivityMgr.Ark.cs:366`）。
- 删跨服榜活动前掂量代价：`100702` 有 `RankID=147|148` 双榜，删＝玩家当期积分/排名清空且不结算发奖。

## ★ 精确下掉「一个」跨服实例：Center 的 `forceremoveglobalactivity <雪花>`（2026-09-16 酒馆争霸误开案）
同一 cfg 同时有「误开的全服实例」和「合法的 iGame 新服单实例」时，**按 cfgId 删会一锅端**：
| GM | 挂在 | 作用域 | 行为 |
|---|---|---|---|
| `forceremoveglobalactivity` | Center `CrossActivityMgr.Ark.cs:331`（Module，可经 GameServer 转发派发） | **Center，`playerIds` 留空** | `DeleteActivityAsync(id, notify:true)` —— **只删这一个实例**，下推各服清镜像+玩家数据+客户端界面 ✅ |
| `removecrossserveractivitybycfgid` | Center `CenterService.Gm.cs:121` | Center | 删该 cfgId **全部**实例（本案会连 4 张合法新服单一起删，得重新提单）❌ |
| `forceremoveserveractivity` | GameServer `ActivityMgr.Ark.cs:447`（"强制删除**单服**活动"） | 本服 | 跨服实例删了会被 Center 同步回来，**不适用跨服** |
| `removeserveractivitybycfgid` | `ActivityMeta.Gm.cs`（player-scope，`playerIds` 必填） | 玩家 | 内部对跨服/Center托管类型转发 Center 的 by-cfgId 版 ⇒ 同样一锅端 |
提单格式（`serverIds` 只是路由，任一活服都行）：
    {"serverIds":"1170","cmd":"forceremoveglobalactivity","playerIds":"","args":["<雪花id>"]}
⚠️ 删跨服榜活动 = 玩家当期积分/排名**清空且不结算发奖**；本案 25,198 人 ⇒ 删 vs 等自然结束要先拍板。

## 11-24 补：prod GM 别拆成多轮审批
- 本账号(linkang)不在 X3 prod GM 审批名单(姚元超/张力/龚亮等)，每提一次就要找人批一次。
- 先只读查基线、再提执行这种两段式会让审批次数翻倍(2803199 退款:querydebt 14832 单独卡了一晚)。做法:执行命令+事后核查命令同批提交，一次审批；基线改用数仓资产流水对账。
- X3 prod 审批名单不同：GM=姚元超/张力/龚亮；邮件=姚元超/蒋华亮/邹翰翎/龚亮。GM+邮件同批时找交集(姚元超/龚亮)一次批完；邮件不必等 GM 执行再提交(用户11-24认可)。

**正式服批量下发玩家级 GM 的做法（2026-11-24，双倍券残留预占 60 人实测）**：按名单循环调用 `send_gm.py --env prod`，每人一单，把单号和玩家的对应存成 json；然后用 `scripts/poll_gm_detail.py <单号...>` 后台轮询，returnInfo 出来就汇总。59 单提交后约 5 分钟就被批完并执行。☠ 释放类 GM 返回 `released=0` 不算失败，只是这个玩家当时没有可释放的东西，汇总时要和报错（errCode≠0）分开统计。案例见 `KB/_自动流水/BUG排查/20261124_双倍券残留预占GM释放/`。


---

# iGame 活动部署单查询 / 提单后核下发（合并自 reference_igame_gm_send，2026-12-01）


## ★查「某活动线上到底几点开/几点关」——只能查 iGame，别信排期表（2026-09-09 首次打通） (原 x3_igame_gm_send)
配置里 X3 节日活动 **TC 全 0**，真实窗口只存在 iGame 部署单里。台账/排期 HTML 的日期是**计划值**，
2026-09-09 实测与线上差了 3 天（推算 W1 到 09-10，实际到 **09-13 23:59:59**），还有活动被排到完全不同的周
（许愿池 105015 排期表写 W3、实际 D0 就上了）。⇒ **凡回答「什么时候开/结束」，必须查 iGame。**

### 查法（走 igame-skill，别自己写脚本）
```powershell
# 1) token 过期先重新认证（约 10 天过期）。X3 gameId=1090
node C:\Users\linkang\.claude\skills\igame-skill\scripts\auth-auto.js 1090
# ☠ 第一次跑常拿到「登录过程中的临时 token」，接口仍回 401「请登录」——再跑一次就好，别急着排查别的
# 2) 拉活动部署列表（总数看 total，pageSize 上限 300，要翻页）
$p = @{pageIndex=1; pageSize=300} | ConvertTo-Json -Compress
node C:\Users\linkang\.claude\skills\igame-skill\scripts\igame-query.js read "activity/config_list/getList" $p
```
- 接口 = `activity/config_list/getList` → `GET /ark/activity/list`（**不是** SKILL.md 速查表里写的 `activity/activityList/getList`，那条不存在）。
- 关键字段：`activityConfigId` / `id`(单号) / `status` / `startTime` / `endTime`（**毫秒**）/ `servers`(二维数组) / `name`(iGame 单名，常带 D0-D9 这种真排期信息)。

### ☠ 判哪张单真生效
同一个 cfg 常有多张单（改过就重提）。判据：
- **`status=19` 且 `createdAt == updatedAt` 且 `responses` 为空 ＝ 作废单**（大富翁 102806 就有 3 张作废的）
- **`status` 5/7/9 且 `responses` 里有 `{"activityId":...,"update":"success","serverId":...}` ＝ 真生效**
- 只按 status 数字猜没用（5/7/9/10/19/4 都出现过），**看有没有 workflow responses 才准**。

### 顺带能查出的两类问题
1. **同一活动服务器批次不一致**：有的 cfg 是 96 服 + 121 服两单都生效，有的只有 96 服一单 ⇒ 少的那批玩家看不到。
2. **单独提单 × GS 绑定撞车**：某活动既被单独提单、又有 `ActvGroupSchedule` 绑定 ⇒ 线上两个实例、窗口还不一样
   （周年庆 100604/103904 实证：单独提单 09-07~09-13 + 绑定带出 09-11~09-21，重叠三天）。
   查法＝把 iGame 单的 cfg 拿去比 `ActvOnline__ActvGroupSchedule.tsv` 的子活动列。

## ★★ iGame 提单后必查「实际下发了没」——网关 success ≠ 部署成功（2026-09-10 实证，9 张单挂了 1 张） (原 x3_igame_gm_send)
`deploy_xxx.py` 打印「提交: 成功 9/9」**只代表网关收单**。真下发结果在 `activity/config_list/getList` 返回的
**`responses`** 字段里，逐服一条：
```json
{"activityId":"7683878036888879104","deployMsg":"","id":14787,"activityConfigId":"101037",
 "serverId":"1420","status":4,"deploy":"success"}
```
**判据 = 数 `deploy=="success"` 的条数是否等于报的服数**；`requests` 只是回放你提的参数，不能拿它当凭证。
- **status 语义（本次实证）**：`4`＝下发成功；**`14`＝下发失败**；`2`＝待审批（历史情形）；`19`＝作废单。
  ⚠️ 2026-09-10 这批**没有卡审批**，`status` 直接到 4 —— 与早前记的「林康号必卡 status=2」不同，**别默认一定要人审**。
- 失败时 `deployMsg` 常为空，真正的原因在 `deploy` 字段里的错误码（如 `1017011`）。

### ☠ 头号失败原因：`BaseActvID` 互斥**按提单当刻的 `now` 判，不看你填的窗口**
`ActivityMgr.cs:977 IsServerActivityBaseActvMutexBlocked`：
```csharp
if (activity.StartTime > now || now >= activity.EndTime) continue;   // 只看"此刻在跑的"
if ((CActvOnline.I(activity.CfgId)?.BaseActvID ?? 0) == baseActvID) return true;
```
→ `CreateNewServerActivity` 返回 null → `ActivityMgr.Ark.cs:173` 抛
**`1017011 ErrCodeActivityCreateFailedServerNotSupported`**。
- **实证**：周年庆大富翁四期共享 `BaseActvID=102803`。09-10 提 W2 的 `102805`（窗口 09-16~09-20，与 W1 完全不重叠），
  但那一刻 W1 的 `102806` 正开着（到 09-13） ⇒ **96 个服全部 deploy 失败**，单 `14792` 落到 `status=14`。
- ⇒ **同 BaseActvID 的下一期，必须等上一期结束之后才能提单**，提前提一定失败。排期时要把「提单时机」和「活动开启时间」分开考虑。
- 只与**本服**活动互斥（合服迁入的 `activity.ServerId != Config.ServerID` 会跳过）。
