SELECT asset_id,reason_id,reason_sub_id,change_type,count(*) events,count(DISTINCT user_id) users,
sum(try_cast(change_count AS bigint)) quantity,min(partition_date) first_day,max(partition_date) last_day
FROM v1041.ods_user_asset WHERE partition_date BETWEEN '2026-06-24' AND '2026-07-01'
AND asset_id IN ('11119595','11119599','11119603','111111018','11112847','11112848','11112849')
AND (reason_id='activity_exchange' OR (asset_id='111111018' AND change_type='1'))
GROUP BY 1,2,3,4 ORDER BY 1,2,3,4