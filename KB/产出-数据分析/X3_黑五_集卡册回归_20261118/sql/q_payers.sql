WITH rl AS (SELECT user_id, CASE WHEN pay_price>=1000 THEN '1超R' WHEN pay_price>=200 THEN '2大R' WHEN pay_price>=50 THEN '3中R' WHEN pay_price>0 THEN '4小R' ELSE '5非R' END r FROM v1090.dl_user_pay_info WHERE partition_date='2026-11-15'),
o AS (SELECT user_id, sum(pay_price) rev FROM v1090.ods_user_order WHERE partition_date BETWEEN '2026-11-16' AND '2026-11-19' AND created_at>=TIMESTAMP '2026-11-16 08:00:00' AND created_at<TIMESTAMP '2026-11-19 08:00:00' AND pay_status=1 AND actual_charge>0 GROUP BY 1),
l AS (SELECT DISTINCT user_id FROM v1090.ods_user_login WHERE partition_date BETWEEN '2026-11-16' AND '2026-11-19' AND created_at>=TIMESTAMP '2026-11-16 08:00:00' AND created_at<TIMESTAMP '2026-11-19 08:00:00'),
a AS (SELECT user_id FROM l UNION SELECT user_id FROM o)
SELECT COALESCE(rl.r,'5非R') r, count(l.user_id) actives, count(o.user_id) payers, sum(o.rev) rev
FROM a LEFT JOIN l ON a.user_id=l.user_id LEFT JOIN o ON a.user_id=o.user_id LEFT JOIN rl ON a.user_id=rl.user_id
GROUP BY 1 ORDER BY 1