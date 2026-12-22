SELECT asset_id, change_type, reason_id, COALESCE(reason_sub_id,'') reason_sub_id,
 count(*) events, count(DISTINCT user_id) users, count(DISTINCT server_id) servers,
 min(TRY_CAST(server_id AS integer)) min_sid, max(TRY_CAST(server_id AS integer)) max_sid,
 sum(change_count) quantity, min(change_count) min_count, max(change_count) max_count,
 min(created_at) first_at, max(created_at) last_at, max(partition_date) last_partition
FROM v1090.ods_user_asset
WHERE partition_date BETWEEN '2026-10-16' AND '2026-11-05'
 AND asset_id IN ('Item_4302','Item_9201004','Item_8501003','Item_165905',
 'Item_166006','Item_166002','Item_166003','Item_166004','Item_166005')
GROUP BY 1,2,3,4 ORDER BY asset_id,change_type,last_at DESC
