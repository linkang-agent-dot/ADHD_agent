SELECT reason_id, change_type, count(*) n, count(distinct user_id) u, min(partition_date) d0, max(partition_date) d1
FROM v1090.ods_user_asset
WHERE partition_date >= '2026-10-12' AND asset_id IN ('Item_230000','Item_230001','Item_230002','Item_230003','Item_230004','Item_230005','Item_230006','Item_230007')
GROUP BY 1,2 ORDER BY n DESC
