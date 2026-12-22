WITH s AS (SELECT DISTINCT server_id FROM v1090.ods_user_activity WHERE partition_date BETWEEN '2026-11-25' AND '2026-11-26' AND activity_type='0' AND try(json_extract_scalar(attribute1,'$.activityCfgID'))='10072106' AND activity_start_time=TIMESTAMP '2026-11-25 08:00:00'),
o AS (SELECT server_id,user_id,sum(CASE WHEN currency_type='usd' THEN actual_charge ELSE pay_price END) fish
 FROM v1090.ods_user_order WHERE partition_date BETWEEN '2026-11-24' AND '2026-11-30' AND created_at>=TIMESTAMP '2026-11-25 08:00:00' AND created_at<TIMESTAMP '2026-11-30 08:00:00' AND pay_status=1 AND server_id IN (SELECT server_id FROM s) AND iap_id IN ('4903063','4903064','4903065','4903066','4903067','4903068','4903069','4903070','4903077','4903078','4903079','4903080','4903081','4903082','4903083','4903084','4903086','4903087','4903088','4903089','4903120','4903121','4903122','4903123','4903124','4903130','4903131') GROUP BY 1,2),
sc AS (SELECT server_id,user_id,sum(try_cast(change_count AS bigint)) score
 FROM v1090.ods_user_asset WHERE partition_date BETWEEN '2026-11-24' AND '2026-11-30' AND created_at>=TIMESTAMP '2026-11-25 08:00:00' AND created_at<TIMESTAMP '2026-11-30 08:00:00'
 AND server_id IN (SELECT server_id FROM s) AND asset_id='Item_9201077' AND reason_id='FishingGame' AND change_type='1' GROUP BY 1,2),
t20 AS (SELECT server_id,user_id FROM (SELECT *,row_number() OVER (ORDER BY score DESC) rn FROM sc) WHERE rn<=20),
g AS (SELECT o.server_id,o.user_id,o.fish,CASE WHEN t20.user_id IS NOT NULL THEN 'top20' ELSE 'other' END grp FROM o LEFT JOIN t20 ON t20.server_id=o.server_id AND t20.user_id=o.user_id),
a AS (SELECT g.grp,
  CASE WHEN a.reason_id='FishingGame' AND a.asset_id='Item_52003' THEN 'atlas'
       WHEN a.reason_id='FishingGame' AND a.asset_id='Item_180112' THEN 'fg_card'
       WHEN a.reason_id='activity_exchange' AND a.reason_sub_id LIKE '10072108%' THEN 'exchange'
       WHEN a.reason_id='Mail' AND a.reason_sub_id='1000501' THEN 'dailyrank' ELSE 'x' END src,
  a.asset_id,sum(try_cast(a.change_count AS bigint)) qty,count(DISTINCT a.server_id||'_'||a.user_id) users
 FROM v1090.ods_user_asset a JOIN g ON g.server_id=a.server_id AND g.user_id=a.user_id
 WHERE a.partition_date BETWEEN '2026-11-24' AND '2026-11-30' AND a.created_at>=TIMESTAMP '2026-11-25 08:00:00' AND a.created_at<TIMESTAMP '2026-11-30 08:00:00' AND a.change_type='1'
  AND ((a.reason_id='FishingGame' AND a.asset_id IN ('Item_52003','Item_180112')) OR (a.reason_id='activity_exchange' AND a.reason_sub_id LIKE '10072108%') OR (a.reason_id='Mail' AND a.reason_sub_id='1000501'))
 GROUP BY 1,2,3)
SELECT * FROM a UNION ALL SELECT grp,'_spend','usd',CAST(round(sum(fish)*100) AS bigint),count(*) FROM g GROUP BY 1
ORDER BY 1,2,3
