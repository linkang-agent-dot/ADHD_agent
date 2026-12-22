WITH x AS (SELECT order_id,count(*) n,count(distinct user_id) users,count(distinct iap_id) skus,
 min(iap_id) sku1,max(iap_id) sku2,min(pay_price) price1,max(pay_price) price2,min(partition_date) d1,max(partition_date) d2
 FROM iceberg.v1090.ods_user_order WHERE partition_date BETWEEN '2026-10-03' AND '2026-11-01' AND pay_status=1
 GROUP BY 1 HAVING count(*)>1)
 SELECT n,users,skus,sku1,sku2,price1,price2,d1,d2,count(*) orderids FROM x GROUP BY 1,2,3,4,5,6,7,8,9