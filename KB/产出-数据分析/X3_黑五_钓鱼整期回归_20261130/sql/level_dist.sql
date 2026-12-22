WITH s AS (SELECT DISTINCT server_id FROM v1090.ods_user_activity WHERE partition_date BETWEEN '2026-11-25' AND '2026-11-26' AND activity_type='0' AND try(json_extract_scalar(attribute1,'$.activityCfgID'))='10072106' AND activity_start_time=TIMESTAMP '2026-11-25 08:00:00'),
a AS (SELECT server_id,user_id,
  1+CAST(floor(date_diff('second',TIMESTAMP '2026-11-25 08:00:00',created_at)/86400.0) AS integer) d,
  sum(CASE WHEN reason_id='FishingGame' AND change_type='2' THEN try_cast(change_count AS bigint) ELSE 0 END) used,
  sum(CASE WHEN change_type='1' THEN try_cast(change_count AS bigint) ELSE -try_cast(change_count AS bigint) END) net
 FROM v1090.ods_user_asset WHERE partition_date BETWEEN '2026-11-24' AND '2026-11-30' AND created_at>=TIMESTAMP '2026-11-25 08:00:00' AND created_at<TIMESTAMP '2026-11-30 08:00:00'
 AND server_id IN (SELECT server_id FROM s) AND asset_id='Item_9201070' GROUP BY 1,2,3),
u AS (SELECT server_id,user_id,sum(used) used,sum(net) bal,count_if(used>0) fdays,max(CASE WHEN used>0 THEN d END) last_d,min(CASE WHEN used>0 THEN d END) first_d FROM a GROUP BY 1,2),
o AS (SELECT server_id,user_id,sum(CASE WHEN currency_type='usd' THEN actual_charge ELSE pay_price END) fish,
  max(CASE WHEN iap_id IN ('4903086','4903087','4903088','4903089') THEN 1 ELSE 0 END) rod
 FROM v1090.ods_user_order WHERE partition_date BETWEEN '2026-11-24' AND '2026-11-30' AND created_at>=TIMESTAMP '2026-11-25 08:00:00' AND created_at<TIMESTAMP '2026-11-30 08:00:00' AND pay_status=1 AND server_id IN (SELECT server_id FROM s) AND iap_id IN ('4903063','4903064','4903065','4903066','4903067','4903068','4903069','4903070','4903077','4903078','4903079','4903080','4903081','4903082','4903083','4903084','4903086','4903087','4903088','4903089','4903120','4903121','4903122','4903123','4903124','4903130','4903131') GROUP BY 1,2),
x AS (SELECT u.*,COALESCE(o.fish,0) fish,COALESCE(o.rod,0) rod,
  CASE WHEN used>=1320 THEN 8 WHEN used>=820 THEN 7 WHEN used>=520 THEN 6 WHEN used>=320 THEN 5 WHEN used>=170 THEN 4 WHEN used>=70 THEN 3 WHEN used>=20 THEN 2 ELSE 1 END lv,
  CASE WHEN COALESCE(o.fish,0)=0 THEN '0free' WHEN o.fish<20 THEN '1lt20' WHEN o.fish<100 THEN '2lt100' ELSE '3ge100' END seg
 FROM u LEFT JOIN o ON o.server_id=u.server_id AND o.user_id=u.user_id WHERE u.used>0)
SELECT seg,lv,count(*) users,sum(used) used,round(avg(used),1) avg_used,round(approx_percentile(bal,0.5),0) med_bal,count_if(bal<10) bal_lt10,count_if(last_d<5) stopped_before_d5,round(avg(fdays),2) avg_fdays,round(sum(fish),2) fish
FROM x GROUP BY 1,2 ORDER BY 1,2
