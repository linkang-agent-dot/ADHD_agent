WITH s AS (SELECT DISTINCT server_id FROM v1090.ods_user_activity WHERE partition_date BETWEEN '2026-11-25' AND '2026-11-26' AND activity_type='0' AND try(json_extract_scalar(attribute1,'$.activityCfgID'))='10072106' AND activity_start_time=TIMESTAMP '2026-11-25 08:00:00'),
sc AS (SELECT server_id,user_id,sum(try_cast(change_count AS bigint)) score
 FROM v1090.ods_user_asset WHERE partition_date BETWEEN '2026-11-24' AND '2026-11-30' AND created_at>=TIMESTAMP '2026-11-25 08:00:00' AND created_at<TIMESTAMP '2026-11-30 08:00:00'
 AND server_id IN (SELECT server_id FROM s) AND asset_id='Item_9201077' AND reason_id='FishingGame' AND change_type='1' GROUP BY 1,2),
o AS (SELECT server_id,user_id,sum(CASE WHEN currency_type='usd' THEN actual_charge ELSE pay_price END) fish
 FROM v1090.ods_user_order WHERE partition_date BETWEEN '2026-11-24' AND '2026-11-30' AND created_at>=TIMESTAMP '2026-11-25 08:00:00' AND created_at<TIMESTAMP '2026-11-30 08:00:00' AND pay_status=1 AND server_id IN (SELECT server_id FROM s) AND iap_id IN ('4903063','4903064','4903065','4903066','4903067','4903068','4903069','4903070','4903077','4903078','4903079','4903080','4903081','4903082','4903083','4903084','4903086','4903087','4903088','4903089','4903120','4903121','4903122','4903123','4903124','4903130','4903131') GROUP BY 1,2),
rk AS (SELECT sc.*,row_number() OVER (ORDER BY score DESC) rn,COALESCE(o.fish,0) fish FROM sc LEFT JOIN o ON o.server_id=sc.server_id AND o.user_id=sc.user_id)
SELECT 'bucket' k, CASE WHEN rn<=3 THEN '01-03' WHEN rn<=20 THEN '04-20' WHEN rn<=50 THEN '21-50' WHEN rn<=100 THEN '51-100' WHEN rn<=200 THEN '101-200' ELSE '201+' END b,
 count(*) users,min(score) min_score,max(score) max_score,round(sum(fish),2) fish,count_if(fish=0) zero_pay,count_if(score>=10000) ge10000
FROM rk GROUP BY 1,2 ORDER BY 2
