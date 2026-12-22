WITH src AS (SELECT * FROM iceberg.v1090.ods_user_order
WHERE partition_date BETWEEN '2026-10-10' AND '2026-11-08'
AND pay_status=1 AND actual_charge>0), w AS (
SELECT '30d' AS window, * FROM src UNION ALL
SELECT '7d' AS window, * FROM src WHERE partition_date>='2026-11-02') SELECT window,count(*) orders,count(distinct order_id) distinct_orders,
count(distinct user_id) payers,count(distinct server_id) servers,round(sum(pay_price),2) gmv,
count_if(iap_id IN ('19220','19221','2810042','2810043','2810045','2810002','2810006','2810016','2810077','2810025','2810030','2810037','2810040','11600','11601','11602','4903005','4903006','4903007')) selected_orders,
count(distinct CASE WHEN iap_id IN ('19220','19221','2810042','2810043','2810045','2810002','2810006','2810016','2810077','2810025','2810030','2810037','2810040','11600','11601','11602','4903005','4903006','4903007') THEN user_id END) selected_buyers,
round(sum(CASE WHEN iap_id IN ('19220','19221','2810042','2810043','2810045','2810002','2810006','2810016','2810077','2810025','2810030','2810037','2810040','11600','11601','11602','4903005','4903006','4903007') THEN pay_price ELSE 0 END),2) selected_gmv
FROM w GROUP BY 1 ORDER BY 1