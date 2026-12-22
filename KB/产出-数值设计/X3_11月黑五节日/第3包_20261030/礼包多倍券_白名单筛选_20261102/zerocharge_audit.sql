SELECT currency_type,pay_channel,server_id,count(*) n,count(distinct user_id) users,count(distinct order_id) orderids,
 min(actual_charge) min_charge,max(actual_charge) max_charge,round(sum(pay_price),2) gmv
 FROM iceberg.v1090.ods_user_order WHERE partition_date BETWEEN '2026-10-03' AND '2026-11-01' AND pay_status=1
 AND (actual_charge<=0 OR actual_charge IS NULL OR order_id IS NULL OR order_id='') GROUP BY 1,2,3