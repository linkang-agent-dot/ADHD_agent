# 【BUG修复】合服后同一活动出现两个（万圣之约）

**结论：是 BUG** · MR：[!4028 master](https://git.tap4fun.com/x3/x3-project/-/merge_requests/4028) / [!4029 dev_festival](https://git.tap4fun.com/x3/x3-project/-/merge_requests/4029)（暂不合入）

## 1. 问题描述
10-19 合服第七批（11 组 20 台）后，从源服迁入的玩家在活动中心看到两个一模一样的「万圣之约」（105608，iGame 单 15201）。合服号 2234406（2390→2430）设备实测：105608、101045 限时抢购A 各 2 份实例、iGame 单号相同；其余第一周活动 1 份。同样受影响：15200 限时抢购A（10-24 开）、15209 深海失忆补开（10-22 开）。

## 2. 根因
- 活动单 10-15 提单时源服还在 → 源服、目标服各建一份实例（同一个 arkActivityId）。
- 合服时源服那份按「单服部署必迁」迁进目标服。
- `ActivityMgr.GetSeaAreaActivityList`（server/GameServer/Modules/ActivityMgr.cs:322-340）对迁入玩家：源服那份恒可见；目标服那份只在「ServerMergeShield 且 合服时间 ≥ 活动开始」时隐藏 → **合服之后才开始的活动两份都下发**。
- 次生风险：拜访礼包每移除一份实例就清空玩家全部邀请函（ActivityVisitPackCondition.cs:221），直接删重复实例会误清仍在用的邀请函。

## 3. 修复说明（全部热更层，3 文件 +126/-2）
- `ActivityMeta.MergeDuplicate.cs`（新）+ `ActivityMeta.cs` HandleServerActivityInfo：同活动号 + 同 iGame 单号的非跨服实例只留一份，优先本服那份；多余那份按原有逻辑从玩家身上移除。
- 回收守卫 `HasOtherRunningInstanceOfCfg`：同活动还有别的未结束实例时，不执行通用 ItemRecycle、不清空邀请函。
- 收窄：只认「同一张单」，同活动分期的不同单不受影响；arkActivityId=0（配置 / 时间轴开的）不处理；跨服活动不处理。主程序的 GetSeaAreaActivityList 不可热更，所以修在玩家侧。

## 4. 验证结果（本地服 3080，2026-10-20，已测试完毕）
造环境：模拟 iGame 部署 105608 + Mongo 复制一份迁入副本（归属 3090、标合服迁入）+ 测试号标成「从 3090 合过来」。

| 项 | 修复前 | 修复后 |
|---|---|---|
| 客户端 105608 实例数 | 2 | 1（留本服那份） |
| 活动页签「万圣之约」 | 2 个 | 1 个 |
| 邀请函 1240 | 5 | 5（未被清空） |

日志：`[MergeArkDuplicate] skip duplicated server activity id=<副本>` + `RemoveActivity : activityId: <副本>`。两支 `dotnet build GameServer.Hotfix` 0 错误；客户端离线编译新增报错 0。截图：同目录 `修复前后对比_页签栏.png`。

## 5. 新老兼容分析
- **结论：纯热更可修**（GameServer.Hotfix + CSSharedHotfix 服务端分支，无配置、无客户端资源）。
- 影响范围：仅服务端热更；客户端、配置表不动。
- 老包行为：与客户端版本无关，老包玩家同样生效（下发列表少一条）。
- 发布顺序：服务端热更即可；最好 10-22 08:00 前，最晚 10-24 08:00。
- 存量数据：已持双份玩家下次同步时自动移走多余那份，当日进度以保留那份为准；服务端残留的源服实例不再下发，是否另清由活动模块负责人定。
- 风险点：同一单号的多份实例只在合服迁移时出现，正常路径不触发。
- 回滚：回退本热更即可，玩家侧恢复原行为（会重新看到两份）。
