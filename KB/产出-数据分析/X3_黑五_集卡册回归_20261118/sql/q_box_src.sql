SELECT asset_id, change_type, reason_id, reason_sub_id, CASE WHEN created_at<TIMESTAMP '2026-11-16 08:00:00' THEN 'pre' ELSE 'main' END ph,
 count(*) n, count(DISTINCT user_id) u, sum(cast(change_count AS bigint)) c
FROM v1090.ods_user_asset WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-19' AND created_at>=TIMESTAMP '2026-11-13 08:00:00' AND created_at<TIMESTAMP '2026-11-19 08:00:00' AND asset_id IN ('Item_230012','Item_230013','Item_230014','Item_230016','Item_230017','Item_230015')
GROUP BY 1,2,3,4,5 ORDER BY 1,2,3,4,5