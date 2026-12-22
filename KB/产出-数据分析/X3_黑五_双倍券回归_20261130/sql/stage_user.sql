WITH srv AS (SELECT DISTINCT server_id FROM iceberg.v1090.ods_user_asset
 WHERE partition_date BETWEEN '2026-11-21' AND '2026-11-30' AND asset_id='Item_3740000' AND change_type='1'
 AND reason_id='activity_reward' AND created_at>=TIMESTAMP '2026-11-21 08:00:00' AND created_at<TIMESTAMP '2026-11-30 00:00:00'), ord AS (SELECT o.user_id,o.server_id,o.iap_id,o.created_at,o.pay_price,upper(o.currency_type) cur
 FROM iceberg.v1090.ods_user_order o JOIN srv ON o.server_id=srv.server_id
 WHERE o.partition_date BETWEEN '2026-10-23' AND '2026-11-30' AND o.pay_status=1 AND o.actual_charge>0
 AND o.created_at>=TIMESTAMP '2026-10-24 08:00:00' AND o.created_at<TIMESTAMP '2026-11-30 00:00:00'), ast AS (SELECT a.user_id,a.server_id,a.created_at,a.change_type,a.reason_id,a.reason_sub_id,a.change_count
 FROM iceberg.v1090.ods_user_asset a JOIN srv ON a.server_id=srv.server_id
 WHERE a.partition_date BETWEEN '2026-11-21' AND '2026-12-02' AND a.asset_id='Item_3740000'),
c AS (SELECT user_id,
 sum(CASE WHEN change_type='1' AND reason_id='activity_reward' AND created_at>=TIMESTAMP '2026-11-21 08:00:00' AND created_at<TIMESTAMP '2026-11-30 00:00:00' THEN change_count ELSE 0 END) got,
 sum(CASE WHEN change_type='2' AND reason_id='buy_gift' AND created_at>=TIMESTAMP '2026-11-21 08:00:00' AND created_at<TIMESTAMP '2026-11-30 00:00:00' THEN change_count ELSE 0 END) used,
 min(CASE WHEN change_type='1' AND reason_id='activity_reward' THEN created_at END) first_got
 FROM ast GROUP BY 1),
o AS (SELECT user_id, max(server_id) server_id,
 sum(CASE WHEN created_at>=TIMESTAMP '2026-11-21 08:00:00' THEN pay_price ELSE 0 END) pay_w,
 sum(CASE WHEN created_at>=TIMESTAMP '2026-11-12 16:00:00' AND created_at<TIMESTAMP '2026-11-21 08:00:00' THEN pay_price ELSE 0 END) pay_p,
 sum(CASE WHEN created_at<TIMESTAMP '2026-11-21 08:00:00' THEN pay_price ELSE 0 END) pay_28,
 sum(CASE WHEN created_at>=TIMESTAMP '2026-11-21 08:00:00' AND iap_id IN ('3740001','3740002','3740003','3740004','3740005','3740006','3740007','3740008','3740009','3740010','3740011','3740012','3740013','3740014','3740015','3740016','3740017','3740018','3740019') THEN pay_price ELSE 0 END) cp_usd,
 count_if(created_at>=TIMESTAMP '2026-11-21 08:00:00' AND iap_id IN ('3740001','3740002','3740003','3740004','3740005','3740006','3740007','3740008','3740009','3740010','3740011','3740012','3740013','3740014','3740015','3740016','3740017','3740018','3740019')) cp_n,
 count(DISTINCT CASE WHEN created_at>=TIMESTAMP '2026-11-21 08:00:00' AND iap_id IN ('3740001','3740002','3740003','3740004','3740005','3740006','3740007','3740008','3740009','3740010','3740011','3740012','3740013','3740014','3740015','3740016','3740017','3740018','3740019') THEN iap_id END) cp_sku,
 sum(CASE WHEN created_at>=TIMESTAMP '2026-11-21 08:00:00' AND iap_id IN ('19220','19221','2810042','2810043','2810045','2810002','2810006','2810016','2810077','2810025','2810030','2810037','2810040','11600','11601','11602','4903005','4903006','4903007') THEN pay_price ELSE 0 END) or_w,
 sum(CASE WHEN created_at>=TIMESTAMP '2026-11-12 16:00:00' AND created_at<TIMESTAMP '2026-11-21 08:00:00' AND iap_id IN ('19220','19221','2810042','2810043','2810045','2810002','2810006','2810016','2810077','2810025','2810030','2810037','2810040','11600','11601','11602','4903005','4903006','4903007') THEN pay_price ELSE 0 END) or_p,
 sum(CASE WHEN created_at<TIMESTAMP '2026-11-21 08:00:00' AND iap_id IN ('19220','19221','2810042','2810043','2810045','2810002','2810006','2810016','2810077','2810025','2810030','2810037','2810040','11600','11601','11602','4903005','4903006','4903007') THEN pay_price ELSE 0 END) or_28,
 min(CASE WHEN iap_id IN ('3740001','3740002','3740003','3740004','3740005','3740006','3740007','3740008','3740009','3740010','3740011','3740012','3740013','3740014','3740015','3740016','3740017','3740018','3740019') THEN created_at END) first_cp
 FROM ord GROUP BY 1),
u AS (SELECT user_id FROM c UNION SELECT user_id FROM o),
r AS (SELECT user_id,rlevel FROM iceberg.v1090.dl_user_rlevel_all_info WHERE partition_date='2026-11-20')
SELECT u.user_id,o.server_id,coalesce(c.got,0) got,coalesce(c.used,0) used,cast(c.first_got as varchar) first_got,
 round(coalesce(o.pay_w,0),2) pay_w,round(coalesce(o.pay_p,0),2) pay_p,round(coalesce(o.pay_28,0),2) pay_28,
 round(coalesce(o.cp_usd,0),2) cp_usd,coalesce(o.cp_n,0) cp_n,coalesce(o.cp_sku,0) cp_sku,
 round(coalesce(o.or_w,0),2) or_w,round(coalesce(o.or_p,0),2) or_p,round(coalesce(o.or_28,0),2) or_28,
 cast(o.first_cp as varchar) first_cp, coalesce(r.rlevel,'none') rlevel
FROM u LEFT JOIN c ON u.user_id=c.user_id LEFT JOIN o ON u.user_id=o.user_id LEFT JOIN r ON u.user_id=r.user_id