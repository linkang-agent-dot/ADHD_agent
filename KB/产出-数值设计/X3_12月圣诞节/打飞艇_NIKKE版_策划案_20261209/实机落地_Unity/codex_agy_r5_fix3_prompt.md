先读错题本：`C:\ADHD_agent\KB\方法论\活动程序开发\X3活动UI复刻换皮错题本.md` 和用户原话台账最新两条 `U57`、`U59`（`C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\实机落地_Unity\用户原话台账_1215验收.md`）。

# 派单 R5-fix3（agy · 彻底替换右上 X2 道具栏为 X3 原生 `UITopResource` + 像素级统一左右列垂直中轴对齐 `U57/U59`）

> **工作目录**：`E:\X3Worktrees\xmas-cannon-nikke-df-20261212`（分支 `feature/xmas-cannon-nikke-df-20261212`，基线 `dfd79fd421e`，Draft MR `!7210`）。
> **严禁操作**：严禁合并 MR、严禁去 Draft、严禁修改盲测原报告、严禁越界修改数值线 5 项配置；C/D/E 剩余空间全程 ≥3 GB。
> **交付目录**：`E:\KB_录屏过程稿_fromD\圣诞打飞艇_Stage4_20261214\R5_fix3_验收交付\`。

---

## 一、必须 100% 落地的 2 项用户最新截图指正 + 2 处微调

1. **【U59 · 砍掉右上自绘 X2 道具栏，100% 替换为 X3 原生顶部资源栏 `UITopResourceActiveConfig`】**
   - 用户明确指出当前右上角细横线+橙加号双条（`Controls/AmmoBg/Icon/Ammo/AmmoPlus` 与 `Controls/EnergyBg/Icon/Energy/EnergyPlus`）是 **X2 格式**，必须全部换成 **X3 原生顶部货币/道具栏**（即 `R5fix2_06` 顶部 `4,465 +` 那套圆角深底胶囊 + 黄色方角 `+` 按钮！）。
   - **做法**：
     - 在 `UIXmasCannon.prefab`（及 `XmasCannonLayout.json` / `UIXmasCannon.cs`）彻底隐藏/删除自绘 X2 双条节点；
     - 参照 `UIHeroExchangePack.cs:167` 给 `UIXmasCannon` 挂/启用 X3 原生 **`UITopResourceActiveConfig`**，在打开与刷新时调用 **`SetResIDsAndTryShow(new[] { 9820091, 9820092 })`**（冰晶炮弹 `9820091` + 齐射能量 `9820092`），并确认点击两个原生 `+` 按钮都能正常打开「获取途径」直购礼包弹窗（若原生 `UITopResource` 对 `9820091/9820092` 默认横向排布，确保不与左上标题「圣夜截击」或副标题发生碰撞；可调右上宽度或缩窄副标题宽度避免重叠，并纳入矩形自动碰撞检查！）。
2. **【U57 · 左右两列 HUD 像素级严格对齐同一垂直中轴 + 统一安全边距】**
   - 对照用户红框反馈图 `C:\Users\linkang\.gemini\antigravity-cli\brain\2566a59c-e21f-4cf5-ab9f-8bb9b2defaf2\.user_uploaded\uploaded_media_1797337945220.jpg`：
   - **左列统一中轴（540×960 坐标系下统一 `centerX = 56`，即 1080p 下 `x = 112px`，所有元素左缘距屏边 ≥ 20px）**：
     - `RankHud`（圆底+「查看排名」文字）、`LuckyHud`（圆底+宝匣+数字+「幸运大奖」文字）、`HistoryHud`（圆底+卷轴+「历史奖励」文字）、以及 `HistoryHud` 正下方 3 个竖排 `UIItemTemplate`（`Recent0/1/2`）**全部严格共用 `centerX = 56`**（误差 ≤ 1px！修复此前 `HistoryLabel` 偏在 `63`、`LuckyHudLabel` 视觉偏左的问题，确保每个标签 `alignment = MiddleCenter` 精准居中在自己图标正下方）；
     - `ScoreHud`（总积分数字+寒铁宝箱）左缘对齐左列安全线（`x ≥ 20px@1080p`），不突出左边界；同时核对德语 `Gesamtpunkte` / `Belohnungsverlauf` / `Glückspreis` 不贴边、不压圆环！
   - **右列统一中轴（540×960 坐标系下统一 `centerX = 486`，即 1080p 下 `x = 972px`，与左列对称留足安全边距）**：
     - `Controls/Outfit`（头像+环+`Lv.X`）、`Controls/Auto`（圆底+图标+`自动炮击`+倒计时）、`Controls/Salvo`（圆底+图标+`齐射/释放中 Xs`）、`Controls/SalvoEnergyBg`（细线暗带+能量小图标+`13/1` 整体居中）、`Controls/Perk`（圆底+礼盒+`炮手特权`）、`Controls/Shop`（圆底+冰弹+`弹药补给`）**全部严格共用 `centerX = 486`**（误差 ≤ 1px！彻底修复此前 `PerkLabel` 与 `ShopLabel` 硬偏到 `483` 而图标在 `497` 的严重错位！）；
     - 适当拉开 `Controls/SalvoEnergyBg`（`13/1` 暗带）与 `Controls/Perk`（`-37%` 红胶囊）之间的垂直间距（至少留 ≥ 14px@1080p 呼吸净空，不再发挤）；
     - 德语 `Kanonier-Vorteile` / `Munitionsnachschub` 在 `centerX = 486` 下启用 `BestFit` 保证右缘距 1080 屏边 ≥ 16px，绝不裁切！
   - **左下角对齐**：`Controls/FreeBg`（`今日免费 x/20`）和 `Controls/Close`（木质返回键）左缘与左列安全线整齐对齐（与 `ActivityTime` 左缘呼应）。
   - **新增硬门槛自动化检查**：在 `R5fix3_矩形与文本碰撞检查.json` 中显式输出 `leftColumnCenterXs` 与 `rightColumnCenterXs` 列表及最大偏差 `maxDeviationPx`（必须 `≤ 1.0px`！），同时保持 0 碰撞、0 出屏！
3. **【2 处微调顺手收干】**
   - 恢复等待刷新文案末尾全角冒号 `距离圣夜号降临还有：`（中/英/德同步规范标点）；
   - 给 `UICoinPusherHistoryReward` 历史奖励弹窗顶部「历史奖励」标题条加纯净半透/羊皮纸顶栏底板（或提高全屏遮罩不透明度），消除标题背后透出主界面「按住开炮，击沉圣夜号…」文字重影（见 `R5fix2_08` 左上）。

---

## 二、验证与交付清单（写到 `E:\KB_录屏过程稿_fromD\圣诞打飞艇_Stage4_20261214\R5_fix3_验收交付\`，全部取自最终同一 SHA）
1. Unity 编译 0 Error，导表通过，提交并推送 `feature/xmas-cannon-nikke-df-20261212`（保持 Draft MR `!7210`）；
2. 补拍受影响的最终 SHA 实机图（并复用未改动的 `R5fix2_05/06/07` 如实记录 SHA 或一并补拍齐 9 组，建议全 9 组快拍一份确保 100% 同 SHA）：
   - `R5fix3_01_主界面待机_中文.png` / `_英语.png` / `_德语.png`（核心验收：**右上 X3 原生 `UITopResource` 双胶囊条 + 左右两列像素级垂直中轴对齐**）
   - `R5fix3_02_齐射3连与连击纯白条.png` + `R5fix3_02b_齐射能力积蓄态.png`
   - `R5fix3_03_四套角色齐射开火差异对照.png`
   - `R5fix3_04_击沉瞬间与等待刷新及升级.png`（验证等待文案带 `：`）
   - `R5fix3_05_炮手特权四态.png`
   - `R5fix3_06_获取途径直购礼包.png`
   - `R5fix3_07_圣夜加冕与原生排名奖励双页签.png`
   - `R5fix3_08_历史奖励三类与角色切换弹窗.png`（验证历史奖励标题背板不透主界面字）
   - `R5fix3_U51_1档_开启.png` / `_2档_开启.png` / `_3档_本期永久.png` / `R5fix3_U54_新号20发.png`
   - `R5fix3_矩形与文本碰撞检查.json`（含中/英/德/齐射/升级五态 + `leftColumnCenterXs` / `rightColumnCenterXs` `maxDeviationPx ≤ 1.0`！）
   - `R5fix3_实机综合演示.mp4`（基于最终 SHA 的 20s 录屏）
3. 释放共享锁并回报结构化回执，交 agy 走第 3 轮独立盲测清零。
