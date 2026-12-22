SELECT iap_id,round(pay_price,2) price,count(*) orders,count(distinct order_id) distinct_orders,
      count(distinct user_id) buyers,round(sum(pay_price),2) gmv,cast(min(created_at) as varchar) first_sale,
      cast(max(created_at) as varchar) last_sale FROM iceberg.v1090.ods_user_order
      WHERE partition_date BETWEEN '2026-10-03' AND '2026-11-01' AND pay_status=1 AND actual_charge>0
      GROUP BY 1,2 ORDER BY gmv DESC