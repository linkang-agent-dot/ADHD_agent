SELECT asset_id, reason_id, change_count, count(*) n, count(DISTINCT user_id) users, min(created_at) t0, max(created_at) t1 FROM v1090.ods_user_asset
WHERE partition_date BETWEEN '2026-11-30' AND '2026-12-01' AND created_at >= TIMESTAMP '2026-11-30 07:59:00' AND change_type='1'
  AND asset_id IN ('Item_11015','Item_11025','Item_11035','Item_54005','Item_82051','Item_82052','Item_82053','Item_180111')
GROUP BY 1,2,3 ORDER BY 1,2,3
