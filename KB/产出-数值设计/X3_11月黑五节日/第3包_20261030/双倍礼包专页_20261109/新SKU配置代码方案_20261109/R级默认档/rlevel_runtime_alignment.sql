WITH orders AS (
 SELECT user_id,pay_price,total_pay_price FROM iceberg.v1090.ods_user_order
 WHERE partition_date BETWEEN '2026-10-10' AND '2026-11-08' AND pay_status=1 AND actual_charge>0
), u AS (SELECT user_id,sum(pay_price) pay30,max(total_pay_price) ltv FROM orders GROUP BY 1),
 r AS (SELECT user_id,rlevel FROM iceberg.v1090.dl_user_rlevel_all_info WHERE partition_date='2026-11-08')
SELECT coalesce(r.rlevel,'unclassified') rlevel,count(*) users,min(ltv) min_ltv,max(ltv) max_ltv,
 min(pay30) min_pay30,max(pay30) max_pay30,
 count_if((r.rlevel='chaoR' AND ltv<1000) OR (r.rlevel='daR' AND (ltv<200 OR ltv>=1000))
 OR (r.rlevel='zhongR' AND (ltv<50 OR ltv>=200)) OR (r.rlevel='xiaoR' AND ltv>=50)) ltv_threshold_mismatch
FROM u LEFT JOIN r ON u.user_id=r.user_id GROUP BY 1 ORDER BY 1
