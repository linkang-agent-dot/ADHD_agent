先读错题本：`C:\ADHD_agent\KB\方法论\活动程序开发\X3活动UI复刻换皮错题本.md` 和 R5 第 3 轮独立盲测报告 `C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\实机落地_Unity\独立盲测记录_R5_第3轮.md`（仅剩 2 个 P0 + 1 个 P1，6/9 已全「无」）。

# 派单 R5-fix4（agy · 极速清零最后 3 条微瑕，拿下第 4 轮独立盲测 9/9 全「无」）

> **工作目录**：`E:\X3Worktrees\xmas-cannon-nikke-df-20261212`（分支 `feature/xmas-cannon-nikke-df-20261212`，基线 `31f59dc9a7a`，Draft MR `!7210`）。
> **交付目录**：`E:\KB_录屏过程稿_fromD\圣诞打飞艇_Stage4_20261214\R5_fix4_验收交付\`（只需快速补拍受影响的 01 三语 + 04 击沉升级等待 + 碰撞检查 JSON，不必重录无关弹窗！）。

## 仅需改动的 3 处极小修复（严禁扩大范围、严禁引入新回归！）
1. **【P0-1 · 英/德主界面 `ScoreHud/Txt`（「已领完」）完整显示不丢词】**
   - `client/Assets/Scripts/UI/Actv/XmasCannon/UIXmasCannon.Hud.cs:107`：`mNativeRewardPercent` 宽从 `46` 放宽至 `76`（居中在宝箱圆环正下方），禁用自动换行并开单行 `BestFit`（最小字号 `8`），确保中文 `已领完`、英文 `All claimed`、德语 `Alles abgeholt` **100% 单行完整显示、绝不截断成 `All`/`Alles`**！
   - 把 `ScoreHud/Txt` 纳入 `R5fix4_矩形与文本碰撞检查.json` 校验无换行/无截断/无出屏。
2. **【P0-2 · 拉开等待刷新态 `RespawnClock` 与左侧总积分 `!` 叹号间距】**
   - `client/Assets/GameMainLogicEditor/XmasCannon/XmasCannonLayout.json` 中把 `RespawnBanner`、`RespawnClock`、`RespawnTimerBg`、`RespawnTimer` 整体右移约 `+34` 基准像素（使 1080p 下 `RespawnClock` 左缘与总积分红 `!` 右缘净空 **≥ 30px**，居中偏右视觉平衡）并重建 `UIXmasCannon.prefab`；
   - 把 `waiting` 态及 `RespawnClock ↔ ScoreHud/Gift` 间距纳入 `R5fix4_矩形与文本碰撞检查.json`（确认 ≥24px、0 碰撞、0 出屏）；
   - 复拍 `R5fix4_04a/04b/04c` 与合图 `R5fix4_04_击沉瞬间与等待刷新及升级.png` 时避开全服藏宝怪跑马灯。
3. **【P1-1 · 顺手修齐 `Rank__RankCfg.tsv` 今日榜 `105130` 的 `RankRewardTitle`】**
   - 将 `gdconfig/tsv/Rank__RankCfg.tsv:345` 中 `105130` 的 `RankRewardTitle` 由裸中文 `排名奖励` 改为 `TXT_XmasCannon_RankRewardTitle`（与 `105131` 一致），跑本地导表确认退出码 0。

## 极速交付清单（写到 `E:\KB_录屏过程稿_fromD\圣诞打飞艇_Stage4_20261214\R5_fix4_验收交付\`）
- Unity 编译 0 Error，导表退出码 0，提交并推送 `feature/xmas-cannon-nikke-df-20261212`（保持 Draft MR `!7210`）；
- 补拍同 SHA 实机图：`R5fix4_01_主界面待机_中文.png` / `_英语.png` / `_德语.png`（验证 `All claimed` / `Alles abgeholt` 完整），`R5fix4_04a_击沉瞬间.png` / `R5fix4_04b_LEVEL_UP.png` / `R5fix4_04c_等待刷新.png` / `R5fix4_04_击沉瞬间与等待刷新及升级.png`（无跑马灯、等待时钟距红 `!` ≥30px），及 `R5fix4_矩形与文本碰撞检查.json`（含中/英/德/齐射/升级/等待 6 态 + `ScoreHud/Txt` 与 `RespawnClock ↔ ScoreHud/Gift` 校验）；
- 释放共享锁并汇报回执，预计 10 分钟内收工！
