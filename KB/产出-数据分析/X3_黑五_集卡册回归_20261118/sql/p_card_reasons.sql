SELECT CASE WHEN asset_id LIKE 'Card_%' THEN 'card' ELSE asset_id END a, change_type, reason_id, count(*) n, count(DISTINCT user_id) u, sum(cast(change_count AS bigint)) cnt, min(created_at) first_at
FROM v1090.ods_user_asset
WHERE partition_date BETWEEN '2026-11-12' AND '2026-11-18'
AND (asset_id BETWEEN 'Card_11232601' AND 'Card_11233109' OR asset_id IN ('Item_230012','Item_230013','Item_230014','Item_230016','Item_230017','Item_230015','Item_230018','Item_230019','Item_230020','Item_82050','Item_151110'))
GROUP BY 1,2,3 ORDER BY 1,2,n DESC
