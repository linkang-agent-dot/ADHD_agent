SELECT user_id, event_id, reason_id, reason_sub_id, min(created_at) at, count(*) n, array_join(array_agg(asset_id||'x'||cast(change_count as varchar)),' ') items
FROM iceberg.v1090.ods_user_asset
WHERE partition_date='2026-11-25' AND user_id IN ('2410187','1831239') AND change_type='1'
  AND reason_id NOT IN ('fishing_hangup_reward') AND (reason_id LIKE '%gift%' OR reason_id LIKE '%fish%' OR reason_id LIKE '%usd%' OR reason_sub_id LIKE '4903%')
GROUP BY 1,2,3,4 ORDER BY 1,5
