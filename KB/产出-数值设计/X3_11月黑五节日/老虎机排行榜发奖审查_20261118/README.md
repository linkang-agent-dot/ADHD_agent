# 星辰命运轮老虎机 103791 排行榜发奖：代码审查（只读，2026-11-18，linkang-b2）

> 基线：`origin/dev_festival` tip **efd7478a51e**（2026-11-18 09:48 UTC）。只读审查，没改代码。修不修等用户点头。

## 结论（给决策者）
- **老虎机只有 1 个榜：跨服榜 RankCfg 103791**，由 Center 结算，没有本服榜，也没有阶段榜。之前两次漏发都是「跨服活动的本服榜没在游戏服放行」，**老虎机现在不在这个坑里**。
- 从结算到发邮件，主链路 **没有发现会必然漏发的 BUG**：Center 活动到点、榜自己的到期计时器、删榜，三条路都会触发发奖，并且有「已发奖」标记防止重复发；Center 重启后会补发。邮件按玩家 ID 走 TGS，玩家离线、合服、迁服都收得到。
- 有 **3 个运维风险** 要在 12-06 结算前知会运营：①活动中途在 iGame 下线或取消，会立刻按当时的名次发奖（P1）；②结算后 10 秒～5 分钟内 Center 崩溃或重启，可能丢邮件（P2）；③以后给老虎机加本服榜会第三次踩坑（P3，现在不触发）。
- **来得及**：线上 103791 排在第三周 **11-30 ～ 12-06**（最晚 11-29 提单），还没部署，结算在 12-06 活动结束时。上面三条都可以靠运维规避；要改代码，也赶得上在 11-29 前热更。

## 「之前 2 次」是哪两次（Jira + git 查证）
| 次 | 活动 | 根因 | 修复 |
|---|---|---|---|
| 1 | 09 月尼罗转盘本服榜 169（2740 服 1～100 名整榜漏发，其中 3 张至尊皮） | 转盘走中心托管，镜像实体 IsGlobal=true；配置把 ActvLuckyWheel.ServerRank 清空了，`CheckCanHaveRank` 直接返回 false | `715da8f233b`（09-15），没有 Jira 单 |
| 2 | 11-07 万圣弹弹乐本服榜 2033 整榜漏发 | 跨服弹珠的本服榜挂在 ActvMarble.ServerRank 上，`ServerActivityRankMeta` 四处 switch 都没有 Marble | X3NEW-3990 / 3991；`8a76130be83` 等（11-09），mailId 4927470 补发 |

Jira 里 **没有老虎机自己的排行榜 BUG 单**。老虎机是黑五新玩法，线上还没跑完过一期。

## 链路（103791）
1. **写分**：每转一次，`ActivityMeta.SlotMachine.cs:162` → `UpdateActivityRankScore(MainRankID=103791, activityId, …, data.rankScore)`（`ActivityMeta.cs:3546`，活动结束或 actvFinish 后不再写）→ `RankMeta.SetTotalScore` → RankType 12 = `CrossRankTypes` → `RankMeta.cs:150` 发给 Center。
2. **Center 建榜**：活动实体 `OnPostInit` → `CrossServerActivityRankMeta.HandleActivityRankInfo`（`CrossServerActivityRankMeta.cs:89`），建榜并写入 endTime = 活动结束时间、deletedTime = 展示结束时间。Center 收分处是 `CrossRankModule.cs:262`。
3. **结算**（三条路，任一条先到都行，`ServerRank.SendRankRewards` 有 `sendMailReward` 标记防重复）：
   - 活动到点：`OnActivityTimeEnd` → `SendActivityRankReward`（`CrossServerActivityRankMeta.cs:47/219`）
   - 榜自己的到期计时器：`ServerRank.StartEndTimer/OnTimeEnd`（`ServerRank.cs:662/715`）。重启加载时 `InitFromData`（:52）会重挂计时器，已过期就立刻结算 ⇒ **重启和热更都不会丢计时器**。
   - 删榜：`SetDeleted`（`ServerRank.cs:156`）会先调 `SendRankRewards`。
4. **发邮件**：`ServerRank.SendRankRewards`（:331）取前 `RankTypeMaxRewardNum`（=100）名 → `MailMgr.SendRankRewardMails`（`MailMgr.Send.cs:190`），先进 **内存延迟队列**，随机等 10 秒～`RewardMailDelayTime`=5 分钟（:225）→ 按 RankRewardSlotCfg 名次区间匹配奖励 → `SendMailToSinglePlayer` → TGS 平台邮件，按玩家 ID 投递。

## 逐项检查
| # | 检查项 | 结论 |
|---|---|---|
| ① | ActvType 有没有被结算白名单放行 | Center 侧 `CrossServerActivityRankMeta.CheckCanHaveRank`（:20）**不按 ActvType 卡**，只排除 KVK 赛季和联盟自身榜，507 放行 ✅。游戏服侧 `ServerActivityRankMeta.CheckCanHaveRank` 在 IsGlobal 时只放行 转盘 / 福箱 / 多阶段 / 抢车位 / 弹珠，**没有 507**（:116～133），但它只管本服榜，老虎机没有本服榜，所以不受影响（见风险 3） |
| ② | 跨服榜、本服榜各自谁触发、在哪结算 | 跨服榜：Center（见上面链路第 3 步）。本服榜：无。阶段榜：无（ActvType 507 不是多阶段） |
| ③ | 合服、迁服、离线会不会漏 | 邮件走 TGS、按玩家 ID 投，与玩家当前所在服和在线状态无关 ✅。合服后玩家 ID 不变，跨服榜也按玩家 ID 记分，只有展示用的 serverId 字段会在下次写分时更新 ✅。103791 配了 `ServerMergeShield=1` |
| ④ | 热更或重启后计时器会不会丢 | 榜的计时器在不热更的程序集里，加载时会重挂，并且有补发 ✅。**例外：结算后的邮件延迟队列只在内存里**（风险 2） |
| ⑤ | 名次区间有没有空洞或重叠 | RankRewardSlotCfg 37910101～08：1 / 2 / 3 / 4-5 / 6-10 / 11-20 / 21-50 / 51-100，**连续，没有重叠** ✅；MaxRankSize = MailMaxRankNum = 100，与最后一档一致 ✅；奖励组 379501～379508 在 Reward 表都存在（7/6/6/6/5/5/3/3 行）✅；邮件模板 1000018 的 {0}{1}{2} 占位与代码传参一致 ✅；上榜门槛 RankCondition = 2500（不满 2500 分的玩家不上榜、不发奖，属于设计） |

## 风险清单
| 级 | 问题 | 证据 | 影响 | 修法 |
|---|---|---|---|---|
| **P1** | **活动中途在 iGame 下线或取消 = 立刻按当时名次发奖** | `CrossActivityMgr.Ark.cs:84-87` 收到 CANCEL/OFFLINE 后调 `DeleteActivityAsync` → `CrossActivityMgr.cs:712` `activity.OnActivityTimeEnd()` → `SendActivityRankReward`；`ServerRank.SetDeleted` 也会先发奖 | 运营如果因为配错「下线重提」，前 100 名会按半程名次先拿一份奖；新实例结束时还会再发一份；而且玩家在新实例里积分从 0 开始。代码里没有修改结束时间的接口，改时间只能下线重提 | **运维**：老虎机在跑期间不要在 iGame 下线或取消；必须下线时先评估「提前发奖」。**代码（可选）**：给 OFFLINE/CANCEL 加「不结算删除」分支（`SetDeleted` 前调 `MarkRankRewardsSent`），要和运营确认口径 |
| **P2** | 结算邮件在内存里延迟 10 秒～5 分钟，崩溃即丢；同时「已发奖」标记已经置位，不会补发 | `MailMgr.Send.cs:223-227`（`mDelaySenderItems` 只在内存）；`ServerRank.cs:343` 先置 `sendMailReward=true`；正常关服时 `MailMgr.cs:61` `OnPreDestroy` 会把队列冲出去，但只是发起异步任务，不等完成；TGS 重试队列 `mSendMailInfos` 也只在内存 | 12-06 结算后 5 分钟内 Center 崩溃或强制重启 ⇒ 部分或全部前 100 名收不到邮件，而且无法自动补发 | **运维**：12-06 结算前后 15 分钟内不要动 Center（部署、重启、扩缩容）；结算后查 Center 日志 `SendRankRewards cfgID:103791` 和 `SendRankRewardMails: ID … data`，日志里有完整名单 JSON，可以照着人工补发。**代码（可选，影响面大）**：把延迟队列落盘，或改成发完再置标记 |
| P3 | 游戏服本服榜白名单里没有 507 | `ServerActivityRankMeta.cs:43-133` | 现在不触发。以后给老虎机加本服榜（RankID 加第二个本服榜，或内容表加 ServerRank）会静默整榜漏发，成为第三次 | 加本服榜时，照弹珠的写法在四处 switch 补 `TRIGGER_TYPE_SLOT_MACHINE`。现在可以先补兜底（`HasLocalRank(cfg.RankID)`），零行为变化 |
| P4 | Center 收到「找不到榜」的分会新建一个无结束时间、无活动信息的孤儿榜 | `CrossRankModule.cs:268` | 只会出现在活动 ID 对不上，或删榜后迟到的分；不影响正常结算，只是留下不会结算的空榜 | 不用修，排查漏发时知道有这种情况即可 |

## 结算日要看的（12-06）
1. Center 日志：`SendRankRewards cfgID:103791, sendMailReward: False` → `SendRankRewardMails: ID: … data` → `OnHandleSendEmail` → `SendMailImp … finished`（DEBUG 才打）/ 不应出现 `SendMailImp: reqId=… err=`。
2. 门槛 2500：覆盖人数少于 100 属于正常，不是漏发（同 2033 补发时的教训）。
3. 结算窗口内 Center 不要部署或重启（P2）。
