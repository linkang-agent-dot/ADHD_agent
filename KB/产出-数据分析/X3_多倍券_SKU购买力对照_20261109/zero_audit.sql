WITH target(iap_id) AS (VALUES ('2810040'),('19220')), src AS (
SELECT iap_id,count(*) orders,round(sum(pay_price),2) gmv FROM iceberg.v1090.ods_user_order
WHERE partition_date BETWEEN '2026-10-10' AND '2026-11-08' AND pay_status=1 AND actual_charge>0
GROUP BY 1) SELECT t.iap_id,coalesce(s.orders,0) orders,coalesce(s.gmv,0) gmv
FROM target t LEFT JOIN src s ON t.iap_id=s.iap_id ORDER BY 1