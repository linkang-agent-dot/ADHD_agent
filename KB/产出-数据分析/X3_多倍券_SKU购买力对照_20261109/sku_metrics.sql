WITH src AS (SELECT * FROM iceberg.v1090.ods_user_order
WHERE partition_date BETWEEN '2026-10-10' AND '2026-11-08'
AND pay_status=1 AND actual_charge>0), w AS (
SELECT '30d' AS window, * FROM src UNION ALL
SELECT '7d' AS window, * FROM src WHERE partition_date>='2026-11-02'), u AS (
SELECT window,iap_id,user_id,count(*) orders, sum(pay_price) gmv,
count(distinct partition_date) days FROM w GROUP BY 1,2,3)
SELECT window,iap_id,sum(orders) orders,count(*) buyers,round(sum(gmv),2) gmv,
count_if(orders>1) repeat_buyers,max(orders) max_user_orders,
round(max(gmv),2) max_user_gmv,round(avg(days),4) average_buying_days
FROM u GROUP BY 1,2 ORDER BY 1,gmv DESC