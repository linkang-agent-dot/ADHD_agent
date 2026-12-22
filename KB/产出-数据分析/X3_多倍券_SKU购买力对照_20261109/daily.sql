WITH src AS (SELECT * FROM iceberg.v1090.ods_user_order
WHERE partition_date BETWEEN '2026-10-10' AND '2026-11-08'
AND pay_status=1 AND actual_charge>0) SELECT partition_date,count(*) orders,
count(distinct order_id) distinct_orders,count(distinct user_id) payers,
round(sum(pay_price),2) gmv FROM src GROUP BY 1 ORDER BY 1