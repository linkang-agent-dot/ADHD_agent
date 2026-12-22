SELECT asset_id, change_type, reason_id, coalesce(reason_sub_id,'') sub, count(*) n, count(distinct user_id) u, sum(TRY_CAST(change_count AS bigint)) qty
FROM v1090.ods_user_asset
WHERE partition_date BETWEEN '2026-10-12' AND '2026-10-18' AND asset_id IN ('Item_230000','Item_230001','Item_230002','Item_230003','Item_230004','Item_230005','Item_230006','Item_230007')
GROUP BY 1,2,3,4
