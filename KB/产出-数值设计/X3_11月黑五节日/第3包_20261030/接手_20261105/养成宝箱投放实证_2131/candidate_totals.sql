SELECT asset_id,change_type,reason_id,count(*) events,count(DISTINCT user_id) users,
 count(DISTINCT server_id) servers,min(TRY_CAST(server_id AS integer)) min_sid,max(TRY_CAST(server_id AS integer)) max_sid,
 sum(change_count) quantity,min(created_at) first_at,max(created_at) last_at
FROM v1090.ods_user_asset
WHERE partition_date BETWEEN '2026-10-16' AND '2026-11-05'
 AND asset_id IN ('Item_4302','Item_9201004','Item_165905','Item_166006')
 AND (reason_id IN ('mail_wonder_booty','wine_cup_reward','use_item','use_item_reward_box','activity_voyage_reward')
 OR (asset_id='Item_166006' AND reason_id='activity_exchange' AND reason_sub_id='101352_135208'))
GROUP BY 1,2,3 ORDER BY 1,2,3
