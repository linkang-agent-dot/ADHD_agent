WITH srv AS (SELECT DISTINCT server_id FROM iceberg.v1090.ods_user_asset
 WHERE partition_date BETWEEN '2026-11-21' AND '2026-11-30' AND asset_id='Item_3740000' AND change_type='1'
 AND reason_id='activity_reward' AND created_at>=TIMESTAMP '2026-11-21 08:00:00' AND created_at<TIMESTAMP '2026-11-30 00:00:00'), ord AS (SELECT o.user_id,o.server_id,o.iap_id,o.created_at,o.pay_price,upper(o.currency_type) cur
 FROM iceberg.v1090.ods_user_order o JOIN srv ON o.server_id=srv.server_id
 WHERE o.partition_date BETWEEN '2026-10-23' AND '2026-11-30' AND o.pay_status=1 AND o.actual_charge>0
 AND o.created_at>=TIMESTAMP '2026-10-24 08:00:00' AND o.created_at<TIMESTAMP '2026-11-30 00:00:00')
SELECT cast(date(created_at) as varchar) day,
 count(DISTINCT user_id) payers, round(sum(pay_price),2) usd,
 count(DISTINCT CASE WHEN iap_id IN ('3740001','3740002','3740003','3740004','3740005','3740006','3740007','3740008','3740009','3740010','3740011','3740012','3740013','3740014','3740015','3740016','3740017','3740018','3740019') THEN user_id END) cp_buyers, count_if(iap_id IN ('3740001','3740002','3740003','3740004','3740005','3740006','3740007','3740008','3740009','3740010','3740011','3740012','3740013','3740014','3740015','3740016','3740017','3740018','3740019')) cp_n,
 round(sum(CASE WHEN iap_id IN ('3740001','3740002','3740003','3740004','3740005','3740006','3740007','3740008','3740009','3740010','3740011','3740012','3740013','3740014','3740015','3740016','3740017','3740018','3740019') THEN pay_price ELSE 0 END),2) cp_usd,
 count(DISTINCT CASE WHEN iap_id IN ('19220','19221','2810042','2810043','2810045','2810002','2810006','2810016','2810077','2810025','2810030','2810037','2810040','11600','11601','11602','4903005','4903006','4903007') THEN user_id END) or_buyers,
 round(sum(CASE WHEN iap_id IN ('19220','19221','2810042','2810043','2810045','2810002','2810006','2810016','2810077','2810025','2810030','2810037','2810040','11600','11601','11602','4903005','4903006','4903007') THEN pay_price ELSE 0 END),2) or_usd,
 round(sum(CASE WHEN iap_id LIKE '3735%' THEN pay_price ELSE 0 END),2) bf3735_usd,
 count(DISTINCT CASE WHEN iap_id LIKE '3735%' THEN user_id END) bf3735_buyers
FROM ord WHERE NOT (created_at>=TIMESTAMP '2026-11-21 00:00:00' AND created_at<TIMESTAMP '2026-11-21 08:00:00')
GROUP BY 1 ORDER BY 1