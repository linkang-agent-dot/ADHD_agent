WITH orders AS (
 SELECT user_id,order_id,iap_id,partition_date,pay_price
 FROM iceberg.v1090.ods_user_order
 WHERE partition_date BETWEEN '2026-10-10' AND '2026-11-08'
   AND pay_status=1 AND actual_charge>0 AND iap_id IN ('19220','19221','2810042','2810043','2810045','2810002','2810006','2810016','2810077','2810025','2810030','2810037','2810040','11600','11601','11602','4903005','4903006','4903007')
), r AS (
 SELECT DISTINCT user_id,partition_date,rlevel
 FROM iceberg.v1090.dl_user_rlevel_all_info
 WHERE partition_date BETWEEN '2026-10-10' AND '2026-11-08'
)
SELECT coalesce(r.rlevel,'unclassified') rlevel,o.iap_id,
 count(*) orders,count(DISTINCT o.order_id) distinct_orders,
 count(DISTINCT o.user_id) buyers,round(sum(o.pay_price),2) gmv,
 min(o.partition_date) first_day,max(o.partition_date) last_day
FROM orders o LEFT JOIN r ON o.user_id=r.user_id AND o.partition_date=r.partition_date
GROUP BY 1,2 ORDER BY 1,2
