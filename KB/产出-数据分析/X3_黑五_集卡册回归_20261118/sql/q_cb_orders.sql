WITH rl AS (SELECT user_id, CASE WHEN pay_price>=1000 THEN '1超R' WHEN pay_price>=200 THEN '2大R' WHEN pay_price>=50 THEN '3中R' WHEN pay_price>0 THEN '4小R' ELSE '5非R' END r FROM v1090.dl_user_pay_info WHERE partition_date='2026-11-15')
SELECT COALESCE(rl.r,'5非R') r, o.iap_id, count(*) orders, count(DISTINCT o.user_id) buyers, sum(o.pay_price) rev,
 sum(CASE WHEN o.actual_charge>0 THEN 0 ELSE 1 END) zero_charge, min(o.created_at) first_at
FROM v1090.ods_user_order o LEFT JOIN rl ON o.user_id=rl.user_id
WHERE o.partition_date BETWEEN '2026-11-13' AND '2026-11-19' AND o.created_at>=TIMESTAMP '2026-11-13 08:00:00' AND created_at<TIMESTAMP '2026-11-19 08:00:00' AND o.pay_status=1 AND o.iap_id IN ('2081001','2081002','2081003','2081004','2081005','2081006','2081007')
GROUP BY 1,2 ORDER BY 2,1