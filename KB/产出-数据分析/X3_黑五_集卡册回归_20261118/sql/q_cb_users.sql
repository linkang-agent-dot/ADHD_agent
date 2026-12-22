WITH rl AS (SELECT user_id, CASE WHEN pay_price>=1000 THEN '1超R' WHEN pay_price>=200 THEN '2大R' WHEN pay_price>=50 THEN '3中R' WHEN pay_price>0 THEN '4小R' ELSE '5非R' END r FROM v1090.dl_user_pay_info WHERE partition_date='2026-11-15'),
o AS (SELECT user_id, min(created_at) first_at,
 sum(CASE WHEN iap_id<>'2081007' THEN pay_price ELSE 0 END) rev_cb, sum(pay_price) rev_all,
 max(CASE WHEN iap_id='2081006' THEN 1 ELSE 0 END) pass, max(CASE WHEN iap_id='2081007' THEN 1 ELSE 0 END) skin,
 max(CASE WHEN iap_id IN ('2081001','2081002','2081003','2081004','2081005') THEN 1 ELSE 0 END) daily,
 count(DISTINCT CASE WHEN iap_id IN ('2081001','2081002','2081003','2081004','2081005') THEN substr(cast(created_at - INTERVAL '8' HOUR AS varchar),1,10) END) daily_days,
 min(actual_charge) min_ac
 FROM v1090.ods_user_order WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-19' AND created_at>=TIMESTAMP '2026-11-13 08:00:00' AND created_at<TIMESTAMP '2026-11-19 08:00:00' AND pay_status=1 AND iap_id IN ('2081001','2081002','2081003','2081004','2081005','2081006','2081007') GROUP BY 1)
SELECT o.*, COALESCE(rl.r,'5非R') r FROM o LEFT JOIN rl ON o.user_id=rl.user_id