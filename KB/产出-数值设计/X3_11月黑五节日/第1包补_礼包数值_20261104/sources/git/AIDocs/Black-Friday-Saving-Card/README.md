# 黑五省省卡（Black Friday Saving Card）· 文档索引

> 从 P2「黑五省省卡」（P2 活动 `21127602`）搬运到 X3。
> 状态（2026-11-03）：**已移植到主工作区（`dev_festival`）、未提交；本地服 + Editor 运行时验证 23 条全部通过，另补测了服务器实例自然结束**（结果见 [05](05-test-run-20261103.md)）。最早在 worktree 分支 `claude/p2-black-friday-card-logic-1b02b2`（基于 `dev`）开发，该分支内容已落后于这里（Reward A 列号、图标、确认文案），以本目录为准。决策按推荐项：D1-A（新 TaskType 904）、D2-A（活动结束回收余券）、D5（按真实折扣写文案）；D3、D4 的落地见 [03](03-Configs.md) §2.4 / §2.7。

| 文档 | 内容 | 读者 |
|---|---|---|
| [00-Overview.md](00-Overview.md) | P2 原逻辑、X3 方案、P2→X3 映射与差异、决策点 | 全员 |
| [01-Implementation-Server.md](01-Implementation-Server.md) | 服务端 904 计数、状态 GM、零改动复用链路及证据、风险 | 服务端 |
| [02-Implementation-Client.md](02-Implementation-Client.md) | 界面 `UIActvSavingCard`、原价确认、刷新时机、prefab 生成方式 | 客户端 |
| [03-Configs.md](03-Configs.md) | 已落表的全部行、导表踩到的两条校验、取号记录 | 配置 |
| [04-test-cases.md](04-test-cases.md) | 场景用例与 GM | 测试 / 自测 |
| [05-test-run-20261103.md](05-test-run-20261103.md) | 2026-11-03 本地运行时验证记录（逐条结果 + 证据） | 测试 / 自测 |

## 一句话方案

X3 已有「持有道具 → 礼包走折扣价」机制（`Pack.Allowance` → `PackAllowance`，服务端校验 + 发货扣券）。
省省卡 = 一个 $4.99 礼包，**发 4 张折扣券**；4 个活动礼包各配一条 `PackAllowance`、各限购 1 次 —— 等价于 P2「买卡后全场折扣」。
活动壳复用 `ActvType=5`（任务模板）+ `UIOverride` 新界面，阶段奖励用新增任务类型 `904`。

## 改动文件

| 端 | 文件 |
|---|---|
| 服务端 | `server/GameServer.Hotfix/PlayerMeta/TriggerMeta.cs`（`TriggerActvBoundPackBuyCount`）、新增 `server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.SavingCard.Gm.cs` |
| 导表脚本 | `gdconfig/Tools/table_exporter/def/tasktype_def.py`（`SPECIAL_PARAMS_COUNTS` 加 `904: 2`） |
| 配置 | `gdconfig/tsv/` 下 ActvOnline / ActvTask / Item / Pack / PackAllowance / Reward / RuleTips / TaskType / `i18n/Text`，及导表产物 `client/Assets/Res/Config/ProtoGen/*`、`CSSharedHotfix/Common/Task/TaskType.cs` |
| 客户端 | 新增 `client/Assets/Scripts/UI/Actv/UIActvSavingCard.cs`、`UI/Gen/Auto_UIActvSavingCard.cs`、`Res/UI/Prefab/Activity/UIActvSavingCard.prefab`、`Editor/UITools/SaveData/UIActvSavingCard.asset`；`Scripts/AutoScan/UITypeAutoRegisterGen.cs` 加一行注册 |
| 图标 / DK | 新增 `client/Assets/Res/UI/Spirits/ItemIcons/New/icon_global_bf_coupon.png(.meta)`；`Display_Item.asset` / `Path_Item.asset` 登记 `DK_icon_global_bf_coupon`；导表产物 `tableResInfo.txt` |
| 临时脚手架 | `client/Assets/_SCGen/Editor/`（prefab 与 SaveData 生成器 + 运行时测试用 `SavingCardTestProbe.cs`，asmdef 为此加了 GameMainLogic / Protobuf 引用）。**未随 2026-11-03 的提交进 `dev_festival`**（直推长期分支、会流到 dev），之后已从主工作区删除。2026-11-04 黑金换皮另用了 `client/Assets/_SCVariant/Editor/`（见 [02 §3.4](02-Implementation-Client.md)），同样不提交 |

## 待办

- 券道具 `1277` 图标：已换新图（选用 A2；仓库里只留 A2 原图 `icon/bf_coupon_A2_raw.png` 与 4 版 prompt，其余 7 张候选在主工作区本地 `icon/`），可替换（[03 §2.1](03-Configs.md)）。
- 运行时验证：R1 在途订单（真机 IAP 活动结束前下单、结束后到账）Editor 复现不了，仍只能真机验。
