WITH s AS (SELECT DISTINCT server_id FROM v1090.ods_user_activity WHERE partition_date BETWEEN '2026-11-25' AND '2026-11-26' AND activity_type='0' AND try(json_extract_scalar(attribute1,'$.activityCfgID'))='10072106' AND activity_start_time=TIMESTAMP '2026-11-25 08:00:00'),
o AS (SELECT server_id,user_id,iap_id,(CASE WHEN currency_type='usd' THEN actual_charge ELSE pay_price END) amt,
  1+CAST(floor(date_diff('second',TIMESTAMP '2026-11-25 08:00:00',created_at)/86400.0) AS integer) d
 FROM v1090.ods_user_order WHERE partition_date BETWEEN '2026-11-24' AND '2026-11-30' AND created_at>=TIMESTAMP '2026-11-25 08:00:00' AND created_at<TIMESTAMP '2026-11-30 08:00:00' AND pay_status=1 AND server_id IN (SELECT server_id FROM s)),
allp AS (SELECT d,count(DISTINCT server_id||'_'||user_id) all_payers,sum(amt) all_rev FROM o GROUP BY 1),
f AS (SELECT * FROM o WHERE iap_id IN ('4903063','4903064','4903065','4903066','4903067','4903068','4903069','4903070','4903077','4903078','4903079','4903080','4903081','4903082','4903083','4903084','4903086','4903087','4903088','4903089','4903120','4903121','4903122','4903123','4903124','4903130','4903131')),
fu AS (SELECT server_id,user_id,min(d) first_d FROM f GROUP BY 1,2),
fd AS (SELECT f.d,count(DISTINCT f.server_id||'_'||f.user_id) buyers,count(*) orders,sum(amt) rev,
  count(DISTINCT CASE WHEN fu.first_d=f.d THEN f.server_id||'_'||f.user_id END) new_buyers
  FROM f JOIN fu ON fu.server_id=f.server_id AND fu.user_id=f.user_id GROUP BY 1),
lg AS (SELECT 1+CAST(floor(date_diff('second',TIMESTAMP '2026-11-25 08:00:00',created_at)/86400.0) AS integer) d,count(DISTINCT server_id||'_'||user_id) dau
 FROM v1090.ods_user_login WHERE partition_date BETWEEN '2026-11-24' AND '2026-11-30' AND created_at>=TIMESTAMP '2026-11-25 08:00:00' AND created_at<TIMESTAMP '2026-11-30 08:00:00' AND server_id IN (SELECT server_id FROM s) GROUP BY 1)
SELECT allp.d,fd.buyers,fd.new_buyers,fd.orders,round(fd.rev,2) rev,allp.all_payers,round(allp.all_rev,2) all_rev,lg.dau
FROM allp LEFT JOIN fd ON fd.d=allp.d LEFT JOIN lg ON lg.d=allp.d ORDER BY 1
