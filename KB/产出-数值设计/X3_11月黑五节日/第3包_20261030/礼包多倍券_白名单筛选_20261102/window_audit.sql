SELECT partition_date,count(*) orders,count(distinct order_id) unique_orders,
 count(distinct user_id) payers,round(sum(pay_price),2) gmv,cast(min(created_at) as varchar) first_event,
 cast(max(created_at) as varchar) last_event FROM iceberg.v1090.ods_user_order
 WHERE partition_date BETWEEN '2026-10-03' AND '2026-11-01' AND pay_status=1 AND actual_charge>0 GROUP BY 1 ORDER BY 1