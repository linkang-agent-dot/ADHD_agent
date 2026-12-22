---
name: reference-x3-server-merge-shield
description: X3 合服活动两维度机制（isGlobal迁不迁 / ServerMergeShield隔不隔）+ 节日活动统一 shield=1 的政策定案；含 08-24 第三次复发的根因=撤销只打了 dev_festival 一边、dev 上同名提交幸存后随合并复活
metadata: 
  node_type: memory
  type: reference
  originSessionId: 0145bd80-2ea4-4663-9ced-44670938ce49
  modified: 2026-08-18T05:46:54.509Z
---

# X3 合服 × 活动：两维度机制 + 节日活动 shield 政策

## 机制（代码实证 `GameServer\Modules\ActivityMgr.cs:242-267`）

**维度1：迁不迁（数据丢不丢）** —— 由部署方式决定，策划不可配：
- 跨服/Center 托管部署（`CreateGlobalServerActivity` → `isGlobal=true`）→ 不迁，目标服有同 ID 副本，Center 补推，玩家无感。
- 单服部署 → 必迁（`IsMergerServerActivity`），不迁数据就没了。
- ⚠️ 跨服活动（`IsCrossActivity`）**完全跳过 shield 判断**——跨服活动填不填 shield 都无效。

**维度2：ServerMergeShield（`ActvOnline` 第44列/0基 idx43，bool）** —— 只管一件事：
- 源服带来的旧活动只对源服玩家可见，这是结构性保证（`lastBeMergeServerID == 源服` 过滤），**与 shield 无关**。
- `shield=1`：合服时间晚于目标服当期活动开始时间的迁入玩家，**看不到目标服当期活动**（被挡门外，两拨人各玩各的到期自然合流）。
- `shield=0/空`：迁入玩家直接并入目标服当期活动。
- 边界坑：shield=0 且两服日历同开同 cfgId 时，迁入玩家理论上**同时看到两期同 cfgId 活动**（列表不按 cfgId 去重）→ 长周期活动可能出"双活动"客诉。

## 政策定案（2026-08-18 用户拍板）

**节日活动一律 shield=1，合服后各服独立玩。**
- 历史事故：`be73a95c`（08-07"X3NEW-节日活动合服后保留"，dev_festival）基于**错误理解**把 137 行节日活动 shield 从 1 清成空——当时以为 shield=1 会把源服玩家的旧活动隐藏掉（实际旧活动可见性与 shield 无关）。
- 撤销：`8b0a5113`（08-18，dev_festival）把这 137 行全部恢复 shield=1，与 dev 口径重新一致。
- 补齐：`4e88b7cd`（08-18）把历史就是空的 109101 节日周卡 / 102250 福箱通行证 / 102251 巡游通行证 / 101407 马戏签到 也补为 1——节日活动 shield 已无空值遗留（103101 寻宝、108201 星光集结仍空但跨服部署=shield 无效，不用管）。⚠️这 4 行在 dev 上仍是空，属 dev_festival 领先 dev 的口径差，发版合并时随流带过去即可。

## 查法速记

- 全表 shield 状态：`awk -F'\t' 'NR>101 && $44!=""{print $1,$3,$44}' tsv/ActvOnline__ActvOnline.tsv`（列名行=第101行，1基第44列）。
- 改 shield：`tsv_edit.py set --col 43`（tsv_edit 是 0 基索引）。


## 🔴 2026-08-24 第三次复发：修复只打了一边，dev 合回来又冲掉了

**现状**：`origin/dev_festival @ 74da3fa8`（dev 合进 dev_festival 那次）之后，那 137 行的 shield **又变回空**。
shield=1 总行数：合并前 `71805496` = **305** → 合并后 = **214**，正好少 137 行。

**根因不是 merge driver 出错**（三方值一查就清楚，driver 判得没毛病）：

| | merge-base | dev | 合并前 dev_festival | 合并后 |
|---|---|---|---|---|
| 100599 / 101026 / 105014 / 102994 / 10071705 … | `1` | `''` | `1` | **`''`** |

一方改（dev 清空）一方没改（dev_festival 保持 base 的 1）→ 取改的那方 = 取空值。**这是 3-way 合并的正确行为。**

**真因：同一个错误改动做了三份，只撤销了一份。**
- `be73a95c`（08-07，**dev_festival**）「X3NEW-节日活动合服后保留」
- `d9ea4f75` + `17fdc0b8`（08-07，**dev**，**同名、各 138 行**）← 独立又做了一遍，**从未撤销**
- `8b0a5113`（08-18 撤销）**只在 dev_festival**：`git merge-base --is-ancestor 8b0a5113 origin/dev` = **false**

⇒ dev 上那份幸存的旧改动，在下一次 dev→dev_festival 合并时把修复吃掉了。

### ★ 通用教训（不止 shield，任何"撤销某个错误改动"都适用）
**撤销一个已经扩散到多个分支的错误改动时，必须逐分支确认改动的所有副本都撤了 —— 只撤自己看得见的那一份，等于给它留了一个会自动复活的备份。**
- 查法：`git log --oneline <base>..origin/<其它分支> -- <文件>` 按**提交标题**找同名/同意图的提交（跨分支重复劳动往往标题一模一样），别只按 commit hash 找。
- 判修复有没有到位：`git merge-base --is-ancestor <修复提交> origin/<每个分支>`，任何一个 false = 那条分支上还留着病灶。
- 复发监控：把「关键列的取值分布」当断言跑，而不是靠人记。本例 = `shield=1 的行数`，一个数字就能发现 305→214。

### 换皮/克隆时的连带影响
**克隆节日活动时别照抄源行的 shield** —— 源行现在（74da3fa8 起）是空的，照抄就继承了这个回归。
周年庆块B 的批次脚本已全部改成显式 `r[43] = "1"`（见 `KB\产出-数值设计\X3_周年庆\配置克隆脚本\`）。

### 要真修的话
必须在 **dev** 上重放一次 `8b0a5113` 的等价操作（把那 137 行恢复 1），否则只修 dev_festival = 第四次重演。

相关：[[reference_x3_actvonline_serverlist_merged_gate]] `KB\产出-数值设计\X3_马戏节\_马戏节_换皮清单与复用说明.md` `KB\产出-数值设计\X3_周年庆\_块B_ID台账与决策记录.md`

## ☠ 2026-10-20 活动单跨合服 ⇒ 迁入玩家看到两个一模一样的活动（万圣之约 105608）
- **成因**：iGame 单 10-15 提单时源服还在（单里同时有源服 2390 和目标服 2430）→ 两服各建一份实例；10-19 合服第七批（master `6ea96ad2e9a`，df 当时还没有）把源服实例按「单服部署必迁」迁进目标服。`ActivityMgr.GetSeaAreaActivityList`（server/GameServer/Modules/ActivityMgr.cs:322-340）对迁入玩家：源服那份恒可见；目标服那份只有 `shield && lastBeMergeServerTime >= StartTime` 才隐藏 ⇒ **合服之后才开始的活动两份都显示**，shield=1 也挡不住。合服前已开始的活动不重复（设备实测 102811 等=1，105608/101045=2）。
- **诊断**：设备 feval（`am.GetActivityIdsByCfgID(cfg).Count`；两个实例 arkActivityId 相同、雪花 id 几乎相等）+ `x3_merge_ticket_audit.py --since "<合服UTC时刻>"`。
- **处置口径**：未开始的单 → 开始前把源服剔出去；已开始的单 → 逐服只删源服那份实例。☠ 删实例前先看该 ActvType 的 `OnRemoveActivity`：拜访礼包（ActivityVisitPackCondition.cs:218-223）会 `RemoveVisitActivityItem` 清空邀请函 1240，不管另一份是否还在跑。
- **预防**：①提单死服闸读 Server 表要用 **origin/master**（合服批次先落 master）；②每批合服公告后、执行前跑一遍 `x3_merge_ticket_audit.py`，命中的单在合服前改掉；③根治在服务端：合服迁移时丢弃「未开始」的源服实例，或 GetSeaAreaActivityList 对同 cfgId 只出一份。
- **10-20 三单处置方案（待用户点头）**：15201 万圣之约(已开)=热更邀请函回收守卫→11 目标服 GMPrint 查实例→只 GMForceRemove 源服那份；15200 抢购A(10-24)/15209 深海补开(10-22,别人单)=开始前下线(recall/cancel，X3 status=4 撤回是否连带删游戏服实例未验证⇒必须设备复查=0)→去掉 20 源服重提→复查=1；收尾跑 audit 命中 0。
- **10-20 用户改口径：防再犯 = 活动内代码改动（取代上面「逐服 GM / 撤单重提」为主线，那两条退为兜底）**，两处都在热更层：
  1. `server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.cs:1806` `HandleServerActivityInfo` 拿到 `GetSeaAreaActivityList` 列表后按 (cfgId, arkActivityId≠0, 非跨服) 去重，只留 `ActivityMgr.GetServerActivity(id).ServerId == Config.ServerID` 那份。☠ `GetSeaAreaActivityList` 本身在 `server/GameServer`（主程序）**不能热更**，所以放玩家侧。同 cfg 不同单（不同期）arkActivityId 不同，不会误杀。
  2. 回收前查同 cfg 是否还有别的实例：`ActivityVisitPackCondition.cs:221`（`RemoveVisitActivityItem` 清空邀请函）+ `ActivityMeta.cs:1026` 通用 `cfg.ItemRecycle`。
  - 依据：列表里没有的 isServer 实例玩家侧会被移除（同函数 ~1940 行），所以去重后多余那份自动下掉，有守卫就不丢道具 ⇒ 热更一次即修好已在线的 15201，15200/15209 也不用撤单。
  - 待确认：服务端残留的那份实例是否另清；已持双份玩家的当日进度以保留那份为准。补丁已提：master !4028（b0d7cdee515）/ dev_festival !4029（799128d28f0），两支 `dotnet build GameServer.Hotfix` 0 错误，未在服实测。worktree `C:/x3p-wt-mergedup`（编译需在 worktree 里按 server/MakeLink.py 的 link_config 建 8 个 junction）。
- **本地服复现配方（10-20 已按此实测通过 ✅，见下行结果）**：①`x3_gm.py --csid 65 "!gm GMDeployAsArkByCfgId 105608 10080 3080"`（CenterService.Gm.cs:138，真实 ark 部署路径，带 arkActivityId）→ `!gm @30978 GMPrintServerActivityByCfgId 105608` 拿实例 id；②`stop_gs.py --server_id 3080 --grace 10`（停服落库）；③Mongo（连接串在 `server/GameServer/bin/Debug/net8.0/config/env/env.local.json` Common.dbUrls，库 `gs_game_3080`）：复制该 ServerActivity 文档，新 `_id`、`serverId=3090`、`isMergerServerActivity=true`、arkActivityId 不变；`ServerPlayer{_id:30978}.basic` 加 `lastBeMergeServerID=3090` / `lastBeMergeServerTime=<now ms>`（字段默认不存在）；④起服 → 客户端 feval/桥数 105608 实例 + `GMAddItem 1240 5`；⑤停服 → 主仓叠加补丁 → `dotnet build GameServer.Hotfix` → 把 `server/Resource/Hotfix/Debug/GameServer.Hotfix.{dll,pdb,md5.json}` 拷进 `bin/.../Hotfix/Debug/`（先备份原件）→ 起服复数：同 ark 两份→一份、邀请函不变、日志 `[MergeArkDuplicate]`；⑥还原：删假文档、unset 两个 basic 字段、还原 dll 与源码、重启。3080 上另有 10-13 别人 GM 开的 105608（无 ark），不动它 ⇒ 预期修复前 3 份、修复后 2 份。
- **10-20 本地服 3080 实测结果（补丁 = !4028/!4029 同一份，叠加在主仓源码编 dll 验证，验完已全部还原）**：修复前客户端 105608 = 2 份、页签两个「万圣之约」；修复后 = 1 份（留本服 3080 那份）、页签一个；日志 `[MergeArkDuplicate] ... skip duplicated server activity id=<副本>` + `RemoveActivity : activityId: <副本>`；邀请函 1240 修复前 5 张 → 修复后仍 5 张（守卫生效）。截图在 `D:/KB_录屏过程稿/产出-交互原型/X3_合服双实例修复验证_20261020/compare_tabs.png`。☠ 3080 部署时有「同服同 cfg 时间重叠」查重（ActivityMgr.Ark.cs `blocked by duplicate`），所以要先删同 cfg 旧实例才能部署；这道查重管不到合服迁移。Center GM 部署走到末尾会因 `response` 为空抛 NRE（line 122），不影响是否建出实例，判据看 GMPrint。
- **✅ 10-20 15:05 线上验证通过**：同设备杀进程重登后 105608=1、101045=1、102811=1 ⇒ 热更生效；14:57 那次是 2 份，因为设备登录早于热更生效，还没走去重。邀请函 1240 数量未用 feval 核（不知道背包 API），靠玩家界面看。
- **10-20 线上热更后复核（14:57，当时未闭环，经过留档）**：!4028/!4029 已于 14:06 合入（master `0ca01385` / df `9bcd9202`）。设备 172.20.170.195:9999（玩家 2234406，2430←2390）feval 仍是 105608=2、101045=2（对照 102811=1），客户端约 14:29 启动。☠ 去重只在登录/重连（`OnPostInit`/`OnLogin`/`OnReconnected` → `HandleServerActivityInfo`）时跑 ⇒ 先问清热更生效时刻：晚于设备登录=让机主杀进程重登再测；早于=查 2430 日志有没有 `[MergeArkDuplicate]`，再查热更 dll 是否加载、线上两份实例 arkActivityId 是否真相同（本地复现是人为设成相同的）。复测命令照抄 [[x3-feval-device-probe]]，判据 `GetActivityIdsByCfgID(105608).Count==1`。
