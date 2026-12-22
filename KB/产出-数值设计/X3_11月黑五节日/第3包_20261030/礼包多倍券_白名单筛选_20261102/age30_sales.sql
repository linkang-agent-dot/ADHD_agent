WITH reg AS (SELECT user_id,min(register_time) rt FROM iceberg.v1090.dl_new_user GROUP BY 1),
  ages AS (SELECT user_id,rt FROM reg),
  o AS (SELECT x.*, date_diff('day',cast(a.rt as date),cast(x.partition_date as date)) age
    FROM iceberg.v1090.ods_user_order x LEFT JOIN ages a ON x.user_id=a.user_id
    WHERE x.partition_date BETWEEN '2026-10-03' AND '2026-11-01' AND x.pay_status=1 AND x.actual_charge>0),
  orders AS (SELECT *,CASE WHEN age IS NULL THEN 'unknown' WHEN age<0 THEN 'negative'
    WHEN age<=7 THEN 'D0-7' WHEN age<=30 THEN 'D8-30' WHEN age<=60 THEN 'D31-60'
    WHEN age<=90 THEN 'D61-90' WHEN age<=180 THEN 'D91-180' ELSE 'D181+' END phase FROM o)
SELECT phase,iap_id,count(*) orders,count(distinct user_id) buyers,
 count(distinct concat(user_id,'|',partition_date)) buying_userdays,round(sum(pay_price),2) gmv,
 round(max(pay_price),2) max_order,cast(min(pay_price) as double) min_price,
 count_if(discount is not null AND discount NOT IN ('','0','1','1.0')) discount_marked_orders
 FROM orders GROUP BY 1,2