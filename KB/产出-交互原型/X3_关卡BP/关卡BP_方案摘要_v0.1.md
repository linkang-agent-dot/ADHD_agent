# X3 关卡BP · 方案摘要 v0.1（2026-10-10）

> 人看的入口 = `关卡BP_方案与可行性_v0.1.html`（A–E 全文 + 证据行号）。口径：`x3-project origin/dev_festival @ 9300fe367df`。状态：调研完成，**未改任何仓库**，等拍板。

## 结论
- **不能纯配置，但约八成复用**。底座 = 积分BP（ActvType 22）+ 直出模式 `ScoreMode=1`：三条轨（Free/Advance/Super）、`Pack=付费1|付费2`、行号显示关卡号、结束邮件补发，这些都是现成的。
- **要新增的两块**：
  1. 进度来源：新增 TaskType 1431 `DigKeysStageReached`，再加一个猜酒杯的同类 TaskType（单参数 = 宿主 AO ID，Set 语义）。TriggerMeta 加 2 个方法，挖孔在 `SettleDigKeysStageComplete` 里成就礼包挂钩旁边加 1 行调用，猜酒杯在通关分支里加 1 行。
  2. 大展示位：`ActvOnline.DK_Video` 填皮肤 `*_entrance_sbs`，视频播放是纯配置。展示位拉大要改 prefab：所有类型 22 的 BP（现网 59 行）共用一个 prefab，所以加一列 `HeaderStyle` 做开关，新节点默认隐藏。
- **工期约 5–6 人日**：服务端 1 · 客户端 2.5–3.5（其中 prefab 由人手调 0.5–1）· 配置 1.5。状态管理层是 0，最大的单项是头部改版。
- **猜酒杯在 X3 还没落地**：它是 P2 ColorGuess 新模块，不是现有的 `ActvTavernAdventure`（ActvType 38，没有关卡）。挖孔 BP 可以先上。

## 坑
- ☠ `ActivityUtils.CheckNeedDouble`：买了至尊档，免费轨奖励翻倍（领奖、一键领、邮件补发三条路径都翻），竞品没有这条。要么算进 ROI，要么加开关关掉（约 0.5d）。
- ☠ 奖励表 `Count` 填**增量**，导表时自动累加。第一行填起始关号，之后填关卡差。配完核对：最后一行阈值 = 最后一关。
- `BuyLv` 必须留空，否则能花钻石买关卡档。`MailID` 必填。GroupSchedule 绑定行要在宿主实例创建之前合入。
- 挖孔奖励关（负数）和循环关（9995+）要沿用 `Level>0 && ≤MAIN_LEVEL_MAX` 过滤。

## 待拍板
1. 猜酒杯 = ColorGuess？2. 一个宿主一个 BP？3. 两档价格，两档要不要包含关系？4. 至尊翻倍保留还是关掉？5. BP 覆盖哪些关卡、皮肤放第几关？6. 入口放宿主界面里，还是用独立图标？7. 大展示位占屏约 40–45%、列表可见约 5 行，能接受吗？8. BP 礼包要不要计入节日累充？
