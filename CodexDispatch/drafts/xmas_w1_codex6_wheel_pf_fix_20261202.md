# 任务：修复 !6136 pf-robot 唯一审查项（`smallRandomWheelSupersededQuotes` 上限与淘汰）并推送

工作目录：`E:\X3Worktrees\small-wheel-df-20261201`
当前分支：`feature/small-random-wheel-df-20261201`（推送至 `origin/dev_small_random_wheel`）

## 背景（pf-robot 仅报这 1 条）
`pf-robot` 对 MR `!6136` 审查 94 文件仅报 1 条：
- 文件：`server/GameServer.Hotfix/PlayerMeta/Activity/SmallRandomWheelPaidOrders.cs` 第 28-37 行 `StoreQuote`
- 问题：`smallRandomWheelSupersededQuotes` 为落库字典（`ActivityData`），每次被替换的旧报价无限追加，无数量上限和淘汰逻辑。
- 注意：不要新增 `ConstCfg` 配置表/proto 字段（免得重导表和扩 diff 范围），用服务端清晰常量上限即可，保持改动最小化、纯服务端。

## 修复要求（最小改动，不碰客户端/TSV/proto）
1. 在 `server/GameServer/Model/SmallRandomWheelPaidOrder.cs` 的 `SmallRandomWheelPurchaseSnapshot` 增加一个 DB 字段 `public long preparedAt;`（默认值 0 兼容旧数据），并在 `ActivityMeta.SmallRandomWheel.cs` 创建新报价快照时写入 `preparedAt = GameTime.Time`。
2. 在 `server/GameServer.Hotfix/PlayerMeta/Activity/SmallRandomWheelPaidOrders.cs`：
   - 定义清晰常量，例如 `internal const int MaxUnsettledSupersededQuotes = 32;`（或类似合理值）。
   - 修改 `StoreQuote(ActivityData data, SmallRandomWheelPurchaseSnapshot quote)`：
     - 将被替换的 `current`（若 `current.token != quote.token`）写入 `data.smallRandomWheelSupersededQuotes[current.token] = current;`（用索引器替代 `.Add` 防止重入异常）。
     - 统计 `smallRandomWheelSupersededQuotes` 中**未结算**报价（`string.IsNullOrEmpty(x.Value.settledOrderKey)`）的数量；若超过 `MaxUnsettledSupersededQuotes`，按 `(preparedAt, token)` 升序淘汰最早的未结算条目，直到未结算数量 <= 上限。
     - **铁律**：绝不淘汰已结算条目（`!string.IsNullOrEmpty(settledOrderKey)`），确保已付款订单的幂等回放与退款核销永不丢失；也检查淘汰过程在 `preparedAt == 0` 的旧数据下稳定无异常。
3. 在 `qa/SmallRandomWheel.ServerTests` 新增专项单测，验证：
   - 连续替换报价超过上限（如 40 次）时，`smallRandomWheelSupersededQuotes` 中未结算条目稳定被裁剪至 `<= MaxUnsettledSupersededQuotes`，且保留最新的未结算报价；
   - 其中夹杂已结算的旧 superseded 报价时，已结算条目绝对不会被淘汰，退款/重投幂等仍正常。
4. 验证（新鲜证据，输出放 `C:\X3Export\small-wheel-pf-fix-20261202\`）：
   - `GameServer` + `GameServer.Hotfix` 编译 0 errors；
   - 跑通全部 4 个测试工程（152 + 新增测试全绿）；
   - 确认 `git diff 2d170e18c47 -- client/ gdconfig/` 完全为空（0 客户端/配置变动），0 `.bytes`。
5. 提交并正常推送到 `origin HEAD:dev_small_random_wheel`（禁止 `--no-verify` / `--force`，禁止合 MR）。
6. 简要回报 commit SHA 和测试结果即可（不必写长报告）。
