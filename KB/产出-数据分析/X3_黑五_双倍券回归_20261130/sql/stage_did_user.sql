WITH srv AS (SELECT DISTINCT server_id FROM iceberg.v1090.ods_user_asset
 WHERE partition_date BETWEEN '2026-11-21' AND '2026-11-30' AND asset_id='Item_3740000' AND change_type='1'
 AND reason_id='activity_reward' AND created_at>=TIMESTAMP '2026-11-21 08:00:00' AND created_at<TIMESTAMP '2026-11-30 00:00:00'), ord AS (SELECT o.user_id,o.server_id,o.iap_id,o.created_at,o.pay_price,upper(o.currency_type) cur
 FROM iceberg.v1090.ods_user_order o JOIN srv ON o.server_id=srv.server_id
 WHERE o.partition_date BETWEEN '2026-10-23' AND '2026-11-30' AND o.pay_status=1 AND o.actual_charge>0
 AND o.created_at>=TIMESTAMP '2026-10-24 08:00:00' AND o.created_at<TIMESTAMP '2026-11-30 00:00:00'),
x AS (SELECT CASE WHEN created_at>=TIMESTAMP '2026-11-21 08:00:00' AND created_at<TIMESTAMP '2026-11-30 00:00:00' THEN 'win' WHEN created_at>=TIMESTAMP '2026-11-17 08:00:00' AND created_at<TIMESTAMP '2026-11-21 08:00:00' THEN 'c1' WHEN created_at>=TIMESTAMP '2026-11-08 08:00:00' AND created_at<TIMESTAMP '2026-11-13 08:00:00' THEN 'c2' END w, CASE WHEN iap_id IN ('3740001','3740002','3740003','3740004','3740005','3740006','3740007','3740008','3740009','3740010','3740011','3740012','3740013','3740014','3740015','3740016','3740017','3740018','3740019') OR iap_id IN ('19220','19221','2810042','2810043','2810045','2810002','2810006','2810016','2810077','2810025','2810030','2810037','2810040','11600','11601','11602','4903005','4903006','4903007') THEN 'fam' WHEN iap_id IN ('207104','207106','207108','207110','207112','208503','208504','208505','208506','208507','280002','280004','280005','3791101','3791102','3791103','3791104','3791105') THEN 'disc'
 WHEN iap_id LIKE '3735%' THEN 'bf' ELSE 'other' END cls, user_id, pay_price FROM ord),
u AS (SELECT user_id,
 sum(CASE WHEN w='win' THEN pay_price ELSE 0 END) all_w, sum(CASE WHEN w='win' AND cls<>'fam' THEN pay_price ELSE 0 END) nf_w,
 sum(CASE WHEN w='c1' THEN pay_price ELSE 0 END) all_c1, sum(CASE WHEN w='c1' AND cls<>'fam' THEN pay_price ELSE 0 END) nf_c1,
 sum(CASE WHEN w='c2' THEN pay_price ELSE 0 END) all_c2, sum(CASE WHEN w='c2' AND cls<>'fam' THEN pay_price ELSE 0 END) nf_c2,
 count_if(w='win' AND cls='fam') fam_n_w FROM x WHERE w IS NOT NULL GROUP BY 1),
b AS (SELECT DISTINCT user_id FROM ord WHERE iap_id IN ('3740001','3740002','3740003','3740004','3740005','3740006','3740007','3740008','3740009','3740010','3740011','3740012','3740013','3740014','3740015','3740016','3740017','3740018','3740019') AND created_at>=TIMESTAMP '2026-11-21 08:00:00'),
c AS (SELECT DISTINCT a.user_id FROM iceberg.v1090.ods_user_asset a JOIN srv ON a.server_id=srv.server_id
 WHERE a.partition_date BETWEEN '2026-11-21' AND '2026-11-30' AND a.asset_id='Item_3740000' AND a.change_type='1' AND a.reason_id='activity_reward'
 AND a.created_at<TIMESTAMP '2026-11-30 00:00:00'),
r AS (SELECT user_id,rlevel FROM iceberg.v1090.dl_user_rlevel_all_info WHERE partition_date='2026-11-20')
SELECT u.user_id, round(all_w,2) all_w, round(nf_w,2) nf_w, round(all_c1,2) all_c1, round(nf_c1,2) nf_c1, round(all_c2,2) all_c2, round(nf_c2,2) nf_c2,
 (b.user_id IS NOT NULL) buyer, (c.user_id IS NOT NULL) claimed, coalesce(r.rlevel,'none') rlevel
FROM u LEFT JOIN b ON u.user_id=b.user_id LEFT JOIN c ON u.user_id=c.user_id LEFT JOIN r ON u.user_id=r.user_id
WHERE all_w>0 AND (all_c1>0 OR all_c2>0)