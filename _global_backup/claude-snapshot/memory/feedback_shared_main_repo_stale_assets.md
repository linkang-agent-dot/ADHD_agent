---
name: feedback_shared_main_repo_stale_assets
description: 共享主仓 C:\x3-project 常比 df11 旧，实机看到「资源不对/裁切」先核主仓有没有 df11 的资源和配置行，再判是不是真 BUG
metadata:
  type: feedback
---
2026-11-04 用户截图「普通版弹窗资源不对」：实为共享主仓 ef3fedabe6c 缺 df11 的 Mecha_SeaDragon_Ordinary.prefab、Path_MechaModel 行和 MechaSkin.DK_Model 格，客户端回退本体红龙原尺寸被裁；df11 本身无误，不需改资源/开 MR。

**Why:** 共享主仓挂着别人的在途本地分支，录屏环境≠合入版本，截图里的问题可能只是环境旧。
**How to apply:** 报「资源错」前沿引用链核：主仓 vs df11 的 配置格→DK→Path→文件 四层各有没有；缺的临时叠加（prefab+meta、客户端 bytes+md5 行、Play 期运行时 DK 登记）验证，录完逐字节还原。相关 [[reference_x3_subactivity_tier_claim]] [[feedback_leader_no_hands_on]]。

- 同类「看起来残留其实不是」（11-04 121 礼包名）：Pack.Name 列只是源文案/备注，**玩家看到的是 i18n `TXT_Pack_Name_<ID>` 的 cn 值**；报文案残留前先查 Text 表对应 key 的 cn 列，别看 tsv 源列下结论。
