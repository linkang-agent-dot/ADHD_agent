SELECT change_type, reason_id, CASE WHEN reason_id LIKE '%recycle%' OR reason_id='buy_gift' OR reason_id LIKE 'activity%' THEN reason_sub_id ELSE '' END sub,
       count(*) n, count(DISTINCT user_id) users, sum(change_count) qty, min(created_at) t0, max(created_at) t1
FROM v1090.ods_user_asset
WHERE partition_date BETWEEN '2026-11-22' AND '2026-11-30' AND asset_id='Item_8501001'
  AND created_at >= TIMESTAMP '2026-11-22 08:00:00'
GROUP BY 1,2,3 ORDER BY 1,6 DESC
