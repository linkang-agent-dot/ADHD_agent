-- 返利到账（reason oap_topup_deliver，玩家领邮件 3000019 时打点）+ 退款追回（oap_topup_refund_recycle，SysOpReason.cs:71）逐笔
SELECT user_id, server_id, CAST(created_at AS varchar) ts, reason_id, change_type, CAST(change_count AS bigint) c
FROM v1090.ods_user_asset
WHERE partition_date>='2026-11-22' AND asset_id='Item_1700' AND created_at>=TIMESTAMP '{S}' AND created_at<TIMESTAMP '{XE}'
  AND reason_id IN ('oap_topup_deliver','oap_topup_refund_recycle')
