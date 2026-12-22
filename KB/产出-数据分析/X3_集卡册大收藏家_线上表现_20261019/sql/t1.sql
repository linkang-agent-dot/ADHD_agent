SELECT partition_date, count(*) n, count(distinct user_id) u, count(distinct asset_id) a
FROM v1090.dl_active_user_asset_balance_d
WHERE partition_date >= '2026-10-17' AND asset_id LIKE 'Card_%'
GROUP BY 1 ORDER BY 1
