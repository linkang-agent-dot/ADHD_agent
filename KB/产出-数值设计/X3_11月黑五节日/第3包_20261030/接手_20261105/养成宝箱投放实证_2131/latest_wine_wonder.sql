WITH m AS (SELECT asset_id,max(partition_date) pd
 FROM v1090.ods_user_asset WHERE partition_date BETWEEN '2026-10-16' AND '2026-11-05'
 AND change_type='1' AND ((asset_id='Item_4302' AND reason_id='mail_wonder_booty')
 OR (asset_id='Item_9201004' AND reason_id='wine_cup_reward')) GROUP BY 1)
SELECT a.asset_id,a.partition_date,reason_id,COALESCE(reason_sub_id,'') reason_sub_id,
 change_count,count(*) events,count(DISTINCT user_id) users,sum(change_count) quantity,
 min(created_at) first_at,max(created_at) last_at
FROM v1090.ods_user_asset a JOIN m ON a.asset_id=m.asset_id AND a.partition_date=m.pd
WHERE a.partition_date BETWEEN '2026-10-16' AND '2026-11-05' AND a.change_type='1'
GROUP BY 1,2,3,4,5 ORDER BY 1,2,3,4,5
