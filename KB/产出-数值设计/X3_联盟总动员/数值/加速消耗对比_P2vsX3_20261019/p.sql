SELECT asset_id, change_type, reason_id, count(*) n, count(distinct user_id) u, sum(TRY_CAST(change_count AS bigint)) qty, min(reason_sub_id) s1, max(reason_sub_id) s2
FROM v1041.ods_user_asset
WHERE partition_date = '2026-10-15' AND asset_id BETWEEN '11111101' AND '11111182' AND length(asset_id)=8
GROUP BY 1,2,3 ORDER BY 1,2,n DESC
