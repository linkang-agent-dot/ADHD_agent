SELECT reason_id, reason_sub_id, count(*) AS events,
       count(DISTINCT user_id) AS players, count(DISTINCT server_id) AS servers,
       sum(try_cast(change_count AS double)) AS dice,
       min(created_at) AS first_at, max(created_at) AS last_at
FROM iceberg.v1090.ods_user_asset
WHERE partition_date >= '2026-10-22' AND partition_date <= '2026-11-05'
  AND asset_id IN ('Item_1057','Item_1058') AND change_type='2'
  AND reason_id='activity_voyage'
GROUP BY reason_id,reason_sub_id
ORDER BY events DESC
LIMIT 70
