先读错题本：`C:\ADHD_agent\KB\方法论\活动程序开发\X3活动UI复刻换皮错题本.md` 和 R6 第 1 轮独立盲测报告 `C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\实机落地_Unity\独立盲测记录_R6_第1轮.md`（仅剩 2 项 P0 + 1 项 P1，`R6-01` 已为「无」）。

# 派单 R6-fix（agy · 精准清零 R6 第 1 轮盲测 3 项差异，拿下 R6 4/4 全「无」）

> **工作目录**：`E:\X3Worktrees\xmas-cannon-nikke-df-20261212`（分支 `feature/xmas-cannon-nikke-df-20261212`，基线 `cefc142ab4a`，Draft MR `!7210`）。
> **正式授权**：继续授权你通过 `x3_agent_queue.py` 获取共享锁并将改动临时 overlay 到 `C:\x3-project` 完成 Unity 编译、实机重拍与还原交接；严禁改数值线 5 项及 `U58` 配置，严禁破坏已 9/9 通过的 UI 布局。
> **交付目录**：`E:\KB_录屏过程稿_fromD\圣诞打飞艇_Stage4_20261214\R6_fix_验收交付\`。

## 仅需改动的 3 处精准修复（绝不扩大范围！）

1. **【P0-1 · 修复 `CoinPusherAwardTips` 开箱第二阶段穿帮成推币机蓝盒】**
   - 文件：`client/Assets/Scripts/UI/CoinPusher/CoinPusherAwardTips.cs`（`ApplyXmasSkin()` 与 `OnHidden()`）。
   - 修复：在 `ApplyXmasSkin()` 中不仅替换 `m_GoCoinLucky.transform.Find("Icon")`（闭合态，用 `DK_XmasCannon_Icon_StageChest` 寒铁雪花宝箱），**必须同步替换开箱态节点 `m_GoCoinLucky.transform.Find("Icon1")` 为打开态圣诞冰晶宝匣 `DK_XmasCannon_Icon_LuckyJackpot`**（并检查 `m_GoCoinLucky` 下是否还有其它推币机蓝礼盒节点一并替换），同时在 `OnHidden()` 中完整备份并还原 `Icon` 与 `Icon1` 的原 Sprite，确保不污染推币机！
   - 实拍交付：`R6fix_02_开奖分池画面.png`、`R6fix_02_开奖获得数量.png`、`R6fix_02_本人幸运开奖动画弹窗.png`（合图），两阶段均 100% 圣诞宝箱画风、0 推币机蓝盒穿帮！

2. **【P0-2 · 打通真实玩家可见按钮进入 `105131` 跨服总榜 + `105130` 本服日榜双榜切换】**
   - 根因：目前主界面可见「查看排名」进圣夜加冕，圣夜加冕点击「查看排名」走 `UIActvScoreTemplate.OpenCannonRank()` → `SingleStageScoreRankCondition.GetActivityRank()` 仅传了单榜 `105131`，导致真实玩家永远点不出 `105130` 本服日榜！
   - 修复：在 `SingleStageScoreRankCondition.GetActivityRank()`（或 `UIActvScoreTemplate.OpenCannonRank()`）为圣夜加冕活动 `10072514` 真正传入双榜 `RankTypes = new List<int> { 105131, 105130 }` 与正确的 `RankIdsByType`（`105131 -> 圣夜加冕活动实例ID`，`105130 -> 圣夜截击活动实例ID`），确保从主界面点击**可见按钮**「查看排名」→ 圣夜加冕点击**可见按钮**「查看排名」→ 原生 `UIRank` 中直接可用底部左右箭头 `< 跨服总榜 >` / `< 本服日榜 >` 真实切换两张榜、并且两张榜各自点击「排名奖励」都能打开对应的奖励页！
   - 实拍交付：在日志 `R6fix_可见入口双榜点击.log` 中记录从主界面可见按钮 → 圣夜加冕可见按钮 → 原生 `UIRank` 真实点击切换双榜与点开两张奖励页的完整操作链，产出 `R6fix_04_跨服总榜105131与本服日榜105130双榜.png`、`R6fix_04a_跨服榜奖励页.png`、`R6fix_04b_本服日榜奖励页.png`！

3. **【P1-1 · 补拍旁观跑马灯完整文案居中实机图】**
   - 用一个未满 3 次上限的中奖账号触发幸运大奖，在旁观者界面等待跑马灯滚动到画面中段时截出清晰完整的 **`R6fix_03_非中奖玩家横幅广播.png`**（完整看清「恭喜 {玩家名} 触发幸运大奖，瓜分奖池 50% 获得 {数量} 枚冰晶炮弹！」且画面无任何打断性弹窗）。

## 交付清单（`E:\KB_录屏过程稿_fromD\圣诞打飞艇_Stage4_20261214\R6_fix_验收交付\`）
- Unity 编译 0 Error，提交并推送至 `feature/xmas-cannon-nikke-df-20261212`（保持 Draft MR `!7210`）；
- 同 SHA 交付：`R6fix_02_本人幸运开奖动画弹窗.png`（及两阶段单图）、`R6fix_03_非中奖玩家横幅广播.png`、`R6fix_04_跨服总榜105131与本服日榜105130双榜.png`（及 `04a/04b` 两张奖励页）、`R6fix_可见入口双榜点击.log`、`R6fix_跨服与幸运开奖实机演示.mp4`（更新带无穿帮圣诞开箱动画的 15~20s 录屏）；
- 还原 `C:\x3-project` 并释放共享锁，清理原始单帧目录保持 C/E 空间充裕，回报结构化回执。
