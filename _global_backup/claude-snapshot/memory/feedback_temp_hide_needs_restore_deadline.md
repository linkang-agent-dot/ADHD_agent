---
name: feedback_temp_hide_needs_restore_deadline
description: 「临时屏蔽 / 占位待美术 / 先留空」必须登记恢复条件+截止日进案子板，否则带着上线（黑五铭牌/背景/SBS三连漏）
metadata:
  type: feedback
---
凡是因为缺资源采取的临时处理，比如改 Category 2→0 屏蔽铭牌、背景先用占位图、DK_Video 先留空，当场就要在 [[project-case-board]] 登记「恢复条件 + 截止日（节日上线前）」。并且禁止用改 Category 的方式屏蔽铭牌：缺资源就补资源，或者从投放侧挡。

**Why:** 2026-11-16 用户在实机上连续发现三类问题：黑金鉴藏家 330 和深渊冠 133~135 穿不上（!5131 / 7e5f42c0f36 改成 0 以后没人恢复）、黑五挚礼背景发糊（11-11 审查已经标了占位，但没人跟进）、哈妮黑金和秋林宁芙没有 SBS（10-31 写了「先留空」）。这三处当初都写了「临时」，后来都没人回头处理，就这么上线了。用户要求全修并把问题沉淀进审查 skill。
**How to apply:** 做临时处理时同步写进案子板。封包前跑 precheck 时必须带 `--client`，机检 BG-01 / SKIN-01 / TITLE-01~04 会把这类问题拦下来（规则见 x3-festival-precheck 的 checklist §2.3）。
另：新图放进受管图集文件夹（Nameplate / ItemIcons 等，见 AtlasPagingConfig.asset），要进 _P* 分页的 packables，不能只手工追加主图集，否则出包会挂（11-16 !5644、11-10 NP_322）。机检 ATLAS-01。
