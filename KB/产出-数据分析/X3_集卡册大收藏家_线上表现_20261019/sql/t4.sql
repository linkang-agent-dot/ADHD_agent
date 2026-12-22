SELECT (TRY_CAST(balance AS bigint) > 0) pos, count(*) n, count(distinct user_id) u
FROM v1090.dl_active_user_asset_balance_d WHERE partition_date='2026-10-18' AND asset_id LIKE 'Card_%' GROUP BY 1
