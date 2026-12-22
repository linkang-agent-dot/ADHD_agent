---
name: reference_x3_hud_group_entry_direct_window
description: X3 HUD 活动组入口代表活动若是直达页签(集卡册入口106113)，点入口绕过活动中心直接开集卡册；UIActvMainPanel 的 mAutoSwitchingTab 防护挡不住
metadata:
  type: reference
---
**现象**：点 HUD「黑五狂欢」(组168) 直接进集卡册，活动中心根本没开。11-12 修过(!5505 eceb5af40c5)，11-14 在 df 共享 Unity 仍复现。

**代表活动怎么选**：`UIMainLeftPart:643/648` 取组内首个活动当组代表，首个恰是 106113 就中招。

**链路**（Codex 01a1d024 11-14 复现，报告 `KB\产出-工具与可视化\X3黑五狂欢误直达集卡册_只读定位_20261114\报告.md`，证据 `E:/X3AlbumReadonly_20261114_1240/`）：HUD 组入口代表活动 aid=AO106113（UIOverride=UIActvCardBookFestivalEntry）→ `UIGiftPack.cs:536` → `UIHelper.OpenActivityPanel:1060` → `TryOpenStandaloneActivityWnd:1081` 判直达界面直接开 UICardBookFestival，UIActvMainPanel 不打开。

**Why 上次没修好**：!5505 只在 UIActvMainPanel 内（OnClickActivityTab 自动切换早返回 + 默认落点避开直达页签），HUD 入口这条路径在面板之前就被拦走。

**How to apply**：修/验「点组入口直跳某全屏页」类 BUG，要把所有入口都过一遍：HUD 组入口代表活动的选择、红点跳转、OpenActivityPanel(activityId) 的独立窗口拦截、面板内页签回调。验收时从真实 HUD 入口点，别只测面板里的页签。修法(11-14 定)=显式 Group 入口复用 GetUIActvMainPanelData(id,true) 开活动中心宿主，保留单活动直达和面板原防护；df/dev/master 三分支同根，都要改。相关：[[x3_activity_list_order]]

**福箱等其他活动开着也会中招**：代表=`UIMainLeftPart.HandleActivityData` 遍历 `ActivityMeta.EnumerateActivityInfos`(= `activityDict.Values` 字典顺序，不按 Priority/AO 号)时组内第一个遇到的活动，之后同组全跳过；代表随下发顺序变，表现因人因登录而异。

**df 修复=950cb62f43e**（UIGiftPack.cs:536 组入口改 `WndMgr.Show<UIActvMainPanel>(GetUIActvMainPanelData(id,true))`）。☠副作用：组入口不再经 TryOpenStandaloneActivityWnd，若远航赛/陨潮/与她同游这类独立窗口活动被配进 HUD 组，会改成开活动中心；配组时注意。
