# Pass24 · 异族大富翁 R11 实机验收与合入 dev_festival 报告（2026-12-10）

## 1. 合入结论（已合并至 `dev_festival`）
- **MR**：`!6206`（`feature/monster-monopoly-df-20261125` → `dev_festival`），用户 2026-12-10 10:36 显式拍板由 agy 直接合入。
- **状态**：**已合并（`merged`）**，Merge Commit SHA：`f3600e814322c394ad0807614ce308182c0204b5`（`2026-12-10 17:15:45+08:00`）。
- **分支最新提交**：`560f328a3a0`（合并 `origin/dev_festival@7fd9eab4d21`；R11 功能提交 `b31734e207c`）。
- **冲突解决（10 文件，0 丢行）**：
  - `Display_Role.asset` / `Path_Role.asset` / `DisplayKeyConfig.cs` / `AllTableDataMd5.txt`：双边并集，保留 `dev_festival` 最新表 MD5 与大富翁 9 张表。
  - `gift.proto`：保留 `dev_festival` 的 `18/19`（小额随机转盘），将 `monsterMonopolyBankToken` 顺延至 tag **`20`**；经纯 .NET `ProtogenCli`（`make g`）重新生成 `gift.cs` 及全套协议、`VersionControl.cs`（`MESSAGE_VERSION = 2694`，`MESSAGE_FILE_MD5 = 436C43F0B865366E5BFAC28AE9275D4E`），通过 pre-commit `check_proto_gen.py`。
  - `UIActvMainSlotItem.cs` / `GiftMeta.cs` / `PayMeta.cs`：完整保留双边逻辑（含 `SetTabLabel`、`CheckSmallRandomWheelPurchase`、`OnDeliveryProductNtfAsync` `try/catch` 及团购/钓鱼发货分支）。
- **自动化验证**：
  - `qa/ClientRules.Tests`：**213/213 PASS**
  - `server/GameServer.Hotfix`：**0 error**（`candidateMessageVersion: 2694`, `local-contract passed: true`）
  - `server/Tests/MonsterMonopoly/MonsterMonopoly.Rules.Tests.csproj`：**32 cases / 323 assertions PASS**
  - `pre-commit`（含 `proto-gen` / `client-rules` / `displaykey` / `atlas paging`）与 `pre-push`（含 `git-lfs` / `gdconfig tsv` / `compat-review`）全过。

## 2. 本轮（R11）全部用户拍板落实清单
1. **独立六页签节日入口（`ActvGroup 179 · 圣夜猎雪`）**：大富翁 `1900510` / 圣诞拼图 `1900513` / 圣夜累充 `1900514`（内嵌每日 `1900516`）/ 圣夜通行证 `1900511` / 圣夜排行 `1900512` / 圣夜集市 `1900515`（独立雪花勋章 `1282`）；2690 夹具克隆独立子表，零污染黑五原件。
2. **特权礼包全项更新（`UICombinationPack` + `ChainPack 900`）**：
   - 隐藏红「权益」角标；新增底部绿色「一键全购 $59.99」（`Pack 2009704`，原价划线 `$79.97`）；重配三档奖励（`825546/825547/825548`，遵守 `500 钻/$ + 500 VIP/$` 与 `≤1.83 骰/$` 防穿底红线）。
   - **三档华丽骰子机制**：蓝柱「霜银蓝晶骰」→ 紫柱「紫金星耀骰」→ 金柱「绯红圣冕至尊骰」（`dice_priv_t1~t3.png`），联动主棋盘 3D 骰子外观/缩放/金色光环与底部掷骰/右侧入口图标，绝不覆盖雪晶定向骰。
   - **`$49.99` 维奥莱特史诗皮肤**：切至 `5302802` + 原生紫色史诗框 `DK_Bg_CM_Item3` + 「史诗皮肤 · 绯红修女 维奥莱特」文案。
3. **通行证至尊轨前置锁 & 排行榜染色**：
   - `1900511` 至尊轨 `$19.99` 客户端（`UIActvBattlePassPop` 灰显+提示）与服务端（`ActivityMeta.CheckMonsterMonopolyBattlePassBuy`）双端校验须先解锁高级轨 `$9.99`。
   - `1900512` 累计积分投弗莱彻返场 `5303001` 与圣夜猎雪染色 `5303002`，跨服 TOP50 投霍普金斯染色 `5303406`（与通行证本体 `53034` 区分）。
4. **底部「累计伤害」进度条修复（U24）**：
   - 恢复 `Fill Area` `9px` 凹槽内缩并改水平 `Filled` 模式（`UIActvMonsterMonopoly.Pass6.cs` + `UIActvMonsterMonopoly.cs`），实机 `9/100` 左端黄色填充已干净落在凹槽金框内，彻底消除九宫格挤压与压框竖条。
   - 视口扩宽至 `780px` 并于合入提交 `b31734e207c` 将档位步距调至 `187px`（第 5 档左缘 `807.5px > 780px` 视口），同时消除右侧空隙与第 5 档数字 `1` 截断。

## 3. 独立盲审（16:45 实机 14 镜）与遗留观察项
- **前轮 5 项 P1 全清零**（`05` 弗莱彻文案、`09` 金柱排版、`11` 圣诞拼图三处统一、`12` 圣夜累充隔离、`13` 去专属红标）。
- **16:45 截屏独立盲审余项（已原样放进唯一 Demo）**：
  1. `P0-1`（`01`/`08`/`10` 右缘截断第 5 档 `1`）：截屏后已在 `b31734e207c` 调 `DAMAGE_STEP_RUNTIME = 187f` 修复并合入 `dev_festival`；为优先让出共享 Unity 供用户手测第一周内容，暂未重占 Unity 补截。
  2. `P1-1`（Tab 1 顶栏货币条在第二行、且行1/行2均显示「圣夜猎雪」）：待用户第一周手测完成后统一回原生行1顶栏。
  3. `P1-2`（`14` `UIActvBattlePassPop` 与 `02` `UIConfirmPopup` 缺原件对照图，另 `11`/`12` 原件图带夹具污染）：画面本身无缺陷，下轮顺手补截纯净原件图。

## 4. 产物路径
- **唯一在线 Demo（需内网账号登录）**：https://demo.tap4fun.com/x3_monopoly_hero_ui_7c84/
- **R11 实机连续录屏（02:32 · 17.6 MB）**：`C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\异族大富翁_开发_20261125\01_异族大富翁_R11实机演示.mp4`
- **共享 Unity 状态**：已于 `16:53:40` 100% 还原 `C:\x3-project` 至 `2682` 基线并释放全部锁（`active_count: 0`, `:21891` 空闲），可直接手测第一周内容。
