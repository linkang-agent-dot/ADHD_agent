---
name: reference_x3_chain_pack_daily_refresh
description: X3 链式/组合礼包「每日限购 vs 本期限购」开关在 ActvOnline.PackDailyRefresh，不在 Pack 表
metadata:
  node_type: memory
  type: reference
  originSessionId: c054217e-131b-4aa3-8e4e-8f13780c658d
  modified: 2026-11-04T06:19:14.507Z
---

X3 链式礼包（ActvType 63 + ChainPackID）每天重置购买次数的开关是 **ActvOnline.PackDailyRefresh**（bool，第32列，按英文表头定位），Pack 表没有这一列。Pack.BuyCount 是每包的限购次数。

- 置 1：服务端 `ActivityMeta.cs:241` 每日调 `GiftMeta.ResetDayChainGift`，客户端 `UIChainPack.cs:96` 倒计时显示下次刷新时间。
- 置空：整期每包只能买 BuyCount 次（=「本期限购」），倒计时显示活动结束时间。
- 2026-11-04 黑五特惠 3735：用户要「本期限购」，leader 派单写成「九个包去掉 PackDailyRefresh」，实际要改的是 AO 106150~152 这三行。案子入口 `KB\产出-数值设计\X3_11月黑五节日\第3包_20261030\3735黑五特惠_20261104\README.md`。

**Why:** 派单常按「限购是礼包属性」去 Pack 表找列，找不到会误判或乱改。
**How to apply:** 改限购口径时先查 AO.PackDailyRefresh，再查 Pack.BuyCount；改完用 bytes 反解确认 AO 的值。参考 [[reference_x3_config_library]]。
