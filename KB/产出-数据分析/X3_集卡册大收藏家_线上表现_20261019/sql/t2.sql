SELECT substr(partition_date,1,7) m, change_type, count(*) n, count(distinct user_id) u
FROM v1090.ods_user_asset
WHERE partition_date >= '2026-04-01' AND partition_date < '2026-07-01' AND asset_id = 'Item_230004'
GROUP BY 1,2 ORDER BY 1,2
