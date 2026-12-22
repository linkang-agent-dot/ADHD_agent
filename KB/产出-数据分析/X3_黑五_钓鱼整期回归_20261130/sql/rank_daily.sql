WITH s AS (SELECT DISTINCT server_id FROM v1090.ods_user_activity WHERE partition_date BETWEEN '2026-11-25' AND '2026-11-26' AND activity_type='0' AND try(json_extract_scalar(attribute1,'$.activityCfgID'))='10072106' AND activity_start_time=TIMESTAMP '2026-11-25 08:00:00'),
sc AS (SELECT server_id,user_id,1+CAST(floor(date_diff('second',TIMESTAMP '2026-11-25 08:00:00',created_at)/86400.0) AS integer) d,sum(try_cast(change_count AS bigint)) score
 FROM v1090.ods_user_asset WHERE partition_date BETWEEN '2026-11-24' AND '2026-11-30' AND created_at>=TIMESTAMP '2026-11-25 08:00:00' AND created_at<TIMESTAMP '2026-11-30 08:00:00'
 AND server_id IN (SELECT server_id FROM s) AND asset_id='Item_9201077' AND reason_id='FishingGame' AND change_type='1' GROUP BY 1,2,3),
rk AS (SELECT *,row_number() OVER (PARTITION BY d ORDER BY score DESC) rn,count_if(score>=1200) OVER (PARTITION BY d) n_ge1200 FROM sc),
o AS (SELECT server_id,user_id,sum(CASE WHEN currency_type='usd' THEN actual_charge ELSE pay_price END) fish
 FROM v1090.ods_user_order WHERE partition_date BETWEEN '2026-11-24' AND '2026-11-30' AND created_at>=TIMESTAMP '2026-11-25 08:00:00' AND created_at<TIMESTAMP '2026-11-30 08:00:00' AND pay_status=1 AND server_id IN (SELECT server_id FROM s) AND iap_id IN ('4903063','4903064','4903065','4903066','4903067','4903068','4903069','4903070','4903077','4903078','4903079','4903080','4903081','4903082','4903083','4903084','4903086','4903087','4903088','4903089','4903120','4903121','4903122','4903123','4903124','4903130','4903131') GROUP BY 1,2),
m AS (SELECT server_id,user_id,array_join(array_agg(cast(try_cast(change_count AS bigint) AS varchar) ORDER BY created_at),',') claims
 FROM v1090.ods_user_asset WHERE partition_date BETWEEN '2026-11-25' AND '2026-11-30' AND created_at>=TIMESTAMP '2026-11-26 08:00:00' AND reason_id='Mail' AND reason_sub_id='1000501' AND asset_id='Item_11011' AND change_type='1' AND server_id IN (SELECT server_id FROM s) GROUP BY 1,2)
SELECT rk.d,rk.rn,rk.server_id,rk.user_id,rk.score,rk.n_ge1200,round(COALESCE(o.fish,0),2) fish5d,m.claims
FROM rk LEFT JOIN o ON o.server_id=rk.server_id AND o.user_id=rk.user_id LEFT JOIN m ON m.server_id=rk.server_id AND m.user_id=rk.user_id
WHERE rk.rn<=25 ORDER BY 1,2
