SELECT asset_id,change_type,reason_id,COALESCE(reason_sub_id,'') reason_sub_id,
 count(*) events,count(DISTINCT user_id) users,sum(change_count) quantity,
 min(change_count) min_count,max(change_count) max_count,
 min(created_at) first_at,max(created_at) last_at
FROM v1090.ods_user_asset
WHERE partition_date BETWEEN '2026-10-16' AND '2026-11-05'
 AND asset_id IN ('Item_55013','Item_55014','Item_55015')
GROUP BY 1,2,3,4 ORDER BY 1,2,3,4
