WITH o AS (SELECT server_id, user_id, iap_id, pay_price, created_at FROM v1090.ods_user_order
 WHERE partition_date BETWEEN '2026-11-22' AND '2026-11-30' AND created_at >= TIMESTAMP '2026-11-23 08:00:00' AND created_at < TIMESTAMP '2026-11-30 08:00:00'
   AND pay_status=1 AND actual_charge>0 AND server_id IN ('1170','1270','1310','1350','1390','1420','1440','1460','1510','1530','1560','1590','1610','1620','1640','1660','1710','1760','1810','1860','1900','1910','1930','1960','1980','2000','2050','2060','2100','2110','2120','2140','2160','2180','2190','2200','2240','2280','2290','2320','2360','2370','2400','2430','2440','2470','2480','2510','2520','2550','2560','2590','2600','2650','2660','2680','2690','2700','2710','2720','2730','2740','2750','2760','2770','2780','2790','2800','2810','2820','2830','2840','2850','2860','2870','2880','2890','2900','2910','2920','2930','2940')),
tot AS (SELECT user_id, sum(pay_price) s FROM o GROUP BY 1),
pre AS (SELECT user_id, sum(pay_price) p FROM v1090.ods_user_order WHERE created_at < TIMESTAMP '2026-11-23 08:00:00' AND pay_status=1 AND actual_charge>0 GROUP BY 1)
SELECT CASE WHEN coalesce(p,0)>=1000 THEN '超R' WHEN p>=200 THEN '大R' WHEN p>=50 THEN '中R' WHEN p>0 THEN '小R' ELSE '非R' END r,
       count(*) payers, round(sum(s),2) rev FROM tot LEFT JOIN pre USING(user_id) GROUP BY 1
