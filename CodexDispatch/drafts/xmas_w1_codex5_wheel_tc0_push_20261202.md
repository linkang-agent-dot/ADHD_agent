# 任务：!6136 小额随机转盘改导表放行 TC=0（iGame 控开）+ 补 Ark 单测 + 提交推送

工作目录：`E:\X3Worktrees\small-wheel-df-20261201`
当前分支：`feature/small-random-wheel-df-20261201`（对应远端 `origin/dev_small_random_wheel`、MR `!6136`）

## 铁律
- 只在 `E:\X3Worktrees\small-wheel-df-20261201` 内操作；**禁止**碰 `C:\x3-project`、共享 Unity、游戏服务器、iGame、Jenkins/Jolt。
- **禁止**提交任何 `.bytes` 文件；**禁止** `git push --no-verify` 或 `--force`；**禁止**去 Draft 或合入 MR `!6136`（只推到 `origin/dev_small_random_wheel` 即可）。
- 所有临时导表/日志产物一律输出到 `C:\X3Export\small-wheel-tc0-20261202\`（不要写 D/E 盘）。

## 执行步骤

### 1. 核对远端基线
- `git fetch origin dev_festival dev_small_random_wheel`
- 核对本地 HEAD 是否已是 `origin/dev_small_random_wheel` 的后代（可 fast-forward 推送）。
- 若 `origin/dev_festival` 有新提交且未合入本地，先干净 merge `origin/dev_festival`（保留当前工作区已核对无误的方案 A3 TSV 改动与 R6 代码改动）。

### 2. 导表代码放行 `ACTV_TYPE_SMALL_RANDOM_WHEEL = 509` 走 `TimeController=0`（iGame 控开）
- 检查 `gdconfig/Tools/table_exporter/PostProcessData.py` 第 1750~1785 行及顶部 import：
  - 将 `ACTV_TYPE_SMALL_RANDOM_WHEEL`（509）加入 `SKIP_TIMECYCLE_CHECK_ACTIVITY_TYPE`（与 `ACTV_TYPE_PREORDER_PACK`、`ACTV_TYPE_EVO_LAB=512`、`ACTV_TYPE_RESIGN` 同口径），附清晰中文注释说明「小额随机转盘 509 走 iGame 部署 `TimeController=0`」。
- 确认 `gdconfig/tsv/ActvOnline__ActvOnline.tsv` 中 `150901` 行保持 `TimeController=0`、`GroupId=10024`、`IsOn=1`、`ActivityBoundPacks` 含全 25 个转盘礼包。
- 保留工作区中现有的方案 A3 全部 TSV 改动（25 包无 `$1.99`、海妖 `1143`、`EnableSixthTier=0`、5 张圣诞累充白名单各追加 25 包）。

### 3. 核查并补全 iGame / Ark 实例的服务端单测
- 检查 `server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.SmallRandomWheel*.cs` 及 `ActivitySmallRandomWheelCondition.cs`，确认当 `150901` 由 iGame/Ark 下发（`activityItem.arkData.arkActivityId > 0`、`isServer = true`、配置 `TimeController = 0`）时，生命周期、资格校验、发奖/退款均无隐性依赖 `TimeCycle`。如有任何阻碍 Ark/iGame 正常开启/下单/结算的缺陷，一并最小化修复。
- 在 `SmallRandomWheel.ServerTests` 中新增针对 iGame/Ark 部署实例的专项单测，至少覆盖：
  1. `TimeController=0` + `arkActivityId > 0` + `isServer = true` 的活动实例经 `OnAddActivity` 初始化、通过资格校验并完成一次完整报价→结算发奖；
  2. 活动时间过期或 `OnRemoveActivity` 后拒绝新报价并正常清理状态；
  3. 确认未破坏既有 149 条单测。

### 4. 全量验证（全部须为最后一次改动后的新鲜证据）
1. **官方导表**：在 worktree 跑官方 `ExportTable.py`（输出隔离到 `C:\X3Export\small-wheel-tc0-20261202\export\`），要求 **exit 0、0 ERROR**；并写脚本检查导出的 `ActvOnline` 二进制/中间索引确认：
   - `150901` 不在 `PlayerActivityIds`、不在 `TimeCycleIndexIds`；
   - `150901` 在 `GroupId2PlayerActivityIds[10024]`、`ActivityTypeIds[509]`，且 25 个礼包均在 `ActivityBoundPackToActvIds` 指向 `150901`。
   - 清理/确保工作区中不残留 `.bytes` 或导出临时产物。
2. **服务端编译 + 专项单测**：`GameServer` + `GameServer.Hotfix` 0 errors；跑通全量转盘+五档规则+券包+团购单测（149+ 新增 Ark 测试全绿）。
3. **客户端离线 CSC**：若改动触及客户端/CSShared 代码则重跑离线 CSC 对比 `origin/dev_festival`（新增 0 error）；若未改动任何客户端/CSShared 源码，核验 `git diff 6186a9ddabf -- client/` 为空并复用上轮基线结果说明即可。
4. **双向丢行审计 + Reward 四项 + DK 增量**：全绿（0 丢行、Reward 4/4、DK 新增 0 阻断 0 告警）。
5. **净文件审计**：`git diff --name-only origin/dev_festival` 中 **0 个 `.bytes` 文件**。

### 5. 提交并推送至远端 `dev_small_random_wheel`
- 将 `PostProcessData.py`、Ark 单测（及如有必要的最小修复）、以及全部方案 A3 TSV 改动提交（清晰中文 commit message）。
- 执行正常 `git push origin HEAD:dev_small_random_wheel`（禁止 `--no-verify` / `--force`）。
- 调 GitLab API 查 MR `!6136`：确认最新 commit SHA、pipeline/状态、`has_conflicts=false`、变更列表中 0 `.bytes`。

### 6. 写回执
- 写入 `C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\小额随机转盘_开发_20261124\TC0与推送回执_20261202.md`，简明列出：
  - commit SHA 与推送后 MR `!6136` 状态（`has_conflicts`、文件数、0 `.bytes`）
  - `PostProcessData.py` 改动摘要 + Ark 单测结果 + 官方导表索引核对结果
  - 各项验证命令结果与证据路径。
