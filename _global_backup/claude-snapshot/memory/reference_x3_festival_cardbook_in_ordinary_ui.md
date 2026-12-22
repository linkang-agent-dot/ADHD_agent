---
name: reference_x3_festival_cardbook_in_ordinary_ui
description: X3节日集卡册被普通册界面UICardBookEntrance装载的根因与分流修法；languageKey区分大小写
metadata:
  node_type: memory
  type: reference
  originSessionId: 0899a95e-9c1c-465e-aa8f-c0e362f98526
  modified: 2026-11-16T10:20:41.665Z
---

- **怎么判断截图是哪个界面**：底栏是「藏品宝箱 / 互赠 / 回收」= 普通册 UICardBookEntrance；节日册 UICardBookFestival 的底栏是五页导航。看到节日册的章节字看不见、标题折行、大奖弹 UIItemInfo（数量 + 使用），先判断是不是装错了界面，再去改样式。
- **根因（11-16）**：玩家信息 → 集卡册走 `CardMgr.GetCardBookIdAuto()`，新册排在最前，节日期会自动选中节日册，却用普通册界面打开。
- **修法**：df 分支 `fix/cardbook-festival-redirect-df-20261116`，提交 51ee824242c。
  - 节日册判据 = `CardGallaryBook.RecycleCoin > 0`，与 `ResolveFestivalBookId` 相同。
  - 自动选册跳过节日册。
  - 显式选中节日册时，转去打开 UICardBookFestival。
  - 普通册大奖位点击改走 `UIBubbleTip.ShowItemTips`（铭牌和皮肤进 UISkinPreview）。
- **被否方案**：遇到节日册一律直接转节日界面。这样节日期普通册就没有入口了（节日界面没有切换按钮）。
- **☠ 坑**：`LocalizationMgr.Get` 用的是 `TryGetValue`，**key 区分大小写**。prefab 的 languageKey 必须和 Text 表 key 逐字一致。`LC_ui_card_collection_endtime` 与表里的 `lc_` 不一致，界面直接显示 key（X3NEW-825 引入）。
- **案卷**：`KB\_自动流水\BUG排查\20261116_集卡册节日册进普通界面\`，含 mr_desc、inspection、gui-evidence。相关：[[feedback_x3_ui_placeholder_text_triage]]
- **11-20 方案翻转（227cef01aac / 248224ba0a1）**：「海域藏品」入口默认进普通册界面；主动选黑五册也仍走普通书架和卡册详情。11-16 的「节日册转 UICardBookFestival」只在 4818 母包里还生效，节日界面没有互赠/许愿入口。
- **11-24 AICS-6b0551e67ca（1622942@1900）实证**：玩家报「黑金册不能分享/许愿」。
  - 16:05 拿到 DLC 4853 后，16:07 SetCardWish 11232702（黑金卡）成功。
  - 客服让点「修复」后清了 DLC，16:51 起回到 4818 母包，问题复现。
  - 同类单先跑 `x3_player_dlc_history.py <uid> --since <日期>` 看是否落在母包，并且别让玩家点修复。
