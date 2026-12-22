WITH r AS (SELECT DISTINCT server_id, user_id FROM iceberg.v1090.ods_user_asset
  WHERE partition_date='2026-11-23' AND asset_id='Item_1277' AND reason_id='item_op_activity_close_item_recycle')
SELECT a.asset_id, a.reason_id, a.reason_sub_id, count(*) events, count(distinct a.user_id) users, sum(a.change_count) qty, min(a.created_at) first_at, max(a.created_at) last_at
FROM iceberg.v1090.ods_user_asset a JOIN r ON a.server_id=r.server_id AND a.user_id=r.user_id
WHERE a.partition_date BETWEEN '2026-11-23' AND '2026-11-24' AND a.change_type='1'
  AND a.created_at >= TIMESTAMP '2026-11-23 07:59:00' AND a.created_at < TIMESTAMP '2026-11-23 10:00:00'
  AND (a.reason_id LIKE '%recycle%' OR (a.reason_id='Mail' AND a.asset_id='Item_1002'))
GROUP BY 1,2,3 ORDER BY 1,2,3
