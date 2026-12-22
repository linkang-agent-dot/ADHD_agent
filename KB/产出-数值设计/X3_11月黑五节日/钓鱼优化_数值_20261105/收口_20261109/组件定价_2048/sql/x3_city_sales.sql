WITH base AS (
SELECT iap_id,user_id,partition_date,pay_price FROM v1090.ods_user_order
WHERE partition_date BETWEEN '2026-04-08' AND '2026-11-09' AND pay_status=1 AND actual_charge>0
AND iap_id IN ('210617','210921'))
SELECT iap_id,substr(partition_date,1,7) mon,count(*) orders,count(DISTINCT user_id) buyers,
round(sum(pay_price),2) revenue,min(partition_date) first_day,max(partition_date) last_day
FROM base GROUP BY 1,2 ORDER BY 1,2