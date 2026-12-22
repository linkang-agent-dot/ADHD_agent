WITH srv AS (SELECT DISTINCT server_id FROM iceberg.v1090.ods_user_asset
 WHERE partition_date BETWEEN '2026-11-21' AND '2026-11-30' AND asset_id='Item_3740000' AND change_type='1'
 AND reason_id='activity_reward' AND created_at>=TIMESTAMP '2026-11-21 08:00:00' AND created_at<TIMESTAMP '2026-11-30 00:00:00'),
o AS (SELECT o.user_id,o.server_id,o.iap_id,o.created_at,o.pay_price,o.order_id FROM iceberg.v1090.ods_user_order o JOIN srv ON o.server_id=srv.server_id
 WHERE o.partition_date BETWEEN '2026-11-21' AND '2026-11-30' AND o.pay_status=1 AND o.actual_charge>0 AND o.iap_id IN ('3740001','3740002','3740003','3740004','3740005','3740006','3740007','3740008','3740009','3740010','3740011','3740012','3740013','3740014','3740015','3740016','3740017','3740018','3740019')
 AND o.created_at>=TIMESTAMP '2026-11-21 08:00:00' AND o.created_at<TIMESTAMP '2026-11-30 00:00:00'),
d AS (SELECT a.user_id,a.server_id,a.created_at,a.reason_sub_id FROM iceberg.v1090.ods_user_asset a JOIN srv ON a.server_id=srv.server_id
 WHERE a.partition_date BETWEEN '2026-11-21' AND '2026-11-30' AND a.asset_id='Item_3740000' AND a.change_type='2'
 AND a.created_at>=TIMESTAMP '2026-11-21 08:00:00' AND a.created_at<TIMESTAMP '2026-11-30 00:00:00')
SELECT (SELECT count(*) FROM o) orders,(SELECT count(*) FROM d) debits,
 (SELECT count(*) FROM o WHERE NOT EXISTS (SELECT 1 FROM d WHERE d.user_id=o.user_id AND abs(date_diff('second',d.created_at,o.created_at))<=5)) orders_without_debit,
 (SELECT count(*) FROM d WHERE NOT EXISTS (SELECT 1 FROM o WHERE d.user_id=o.user_id AND abs(date_diff('second',d.created_at,o.created_at))<=5)) debits_without_order,
 (SELECT count(*) FROM (SELECT user_id,iap_id FROM o GROUP BY 1,2 HAVING count(*)>1)) dup_user_sku