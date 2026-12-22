WITH srv AS (SELECT DISTINCT server_id FROM iceberg.v1090.ods_user_asset
 WHERE partition_date BETWEEN '2026-11-21' AND '2026-11-30' AND asset_id='Item_3740000' AND change_type='1'
 AND reason_id='activity_reward' AND created_at>=TIMESTAMP '2026-11-21 08:00:00' AND created_at<TIMESTAMP '2026-11-30 00:00:00'),
d AS (SELECT DISTINCT a.user_id FROM iceberg.v1090.ods_user_asset a JOIN srv ON a.server_id=srv.server_id
 WHERE a.partition_date BETWEEN '2026-11-26' AND '2026-11-30' AND a.asset_id IN ('Item_1278','Item_1279') AND a.change_type='2' AND a.reason_id='buy_gift'
 AND a.created_at<TIMESTAMP '2026-11-30 00:00:00'),
o AS (SELECT o.user_id, count_if(o.created_at<TIMESTAMP '2026-11-26 00:00:00') n_before, count_if(o.created_at>=TIMESTAMP '2026-11-26 00:00:00') n_after
 FROM iceberg.v1090.ods_user_order o JOIN srv ON o.server_id=srv.server_id
 WHERE o.partition_date BETWEEN '2026-11-21' AND '2026-11-30' AND o.pay_status=1 AND o.actual_charge>0 AND o.iap_id IN ('3740001','3740002','3740003','3740004','3740005','3740006','3740007','3740008','3740009','3740010','3740011','3740012','3740013','3740014','3740015','3740016','3740017','3740018','3740019')
 AND o.created_at>=TIMESTAMP '2026-11-21 08:00:00' AND o.created_at<TIMESTAMP '2026-11-30 00:00:00' GROUP BY 1)
SELECT (d.user_id IS NOT NULL) used_discount, (o.n_before>0) cp_before, (o.n_after>0) cp_after, count(*) users
FROM o FULL JOIN d ON o.user_id=d.user_id GROUP BY 1,2,3 ORDER BY 1,2,3