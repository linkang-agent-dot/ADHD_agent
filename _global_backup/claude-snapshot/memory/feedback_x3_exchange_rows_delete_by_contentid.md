---
name: feedback_x3_exchange_rows_delete_by_contentid
description: 删/重建 ActvExchange 兑换行要按 ContentID 圈，别按 ID 号段；850101–103 属挖孔 8501，被钓鱼重建误删
metadata:
  node_type: memory
  type: feedback
  originSessionId: d220d96d-4fdc-4686-b651-c8cee1d5cc04
  modified: 2026-11-12T10:23:13.600Z
---

删或重建 ActvExchange 兑换行时，要按 ContentID 圈出要动的行，再查 ActvOnline 里还有谁的 ContentID 指向它，最后才删。不要按兑换 ID 号段删。

**Why:** 11-10 df 提交 3388bff854c 重建钓鱼商店（ContentID 8502），「删旧23行」时按 850101–850123 号段删，把 ContentID 8501 的 850101–103 也删了。这 3 行是能量铲和加速，属于挖孔无人机补给站：`UIDigKeysShop` 按 `ActvOnline.ContentID` 取 `CActvExchange.ContentIndexIds`，黑五挖孔 108502 的 ContentID 就是 8501，删了它的商店就空了。线上 108501 在 9/28–10/23 有 1141 人兑换过这 3 行。这个问题是在 !5483（df→master）复核时查出来的。

**How to apply:**
- 兑换号段跨 ContentID 是常态，号段前缀跟 ContentID 不一定对应。
- 判断是否线上用过：Datain `ods_user_asset` 里看 change_type='2' 且 reason_id='activity_exchange' 的行，reason_sub_id 格式是 `{ActvOnline cfgID}_{兑换ID}`。
- 相关：[[feedback_config_finding_check_referrers_first]]、[[reference_x3_datain_asset_query]]。
