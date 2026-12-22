WITH p AS (SELECT DISTINCT user_id FROM v1090.ods_user_asset WHERE partition_date BETWEEN '2026-11-22' AND '2026-11-30'
           AND asset_id='Item_8501001' AND change_type='2' AND reason_id='dig_keys'),
o AS (SELECT server_id, user_id, iap_id, pay_price, created_at FROM v1090.ods_user_order
 WHERE partition_date BETWEEN '2026-11-22' AND '2026-11-30' AND created_at >= TIMESTAMP '2026-11-23 08:00:00' AND created_at < TIMESTAMP '2026-11-30 08:00:00'
   AND pay_status=1 AND actual_charge>0 AND server_id IN ('1170','1270','1310','1350','1390','1420','1440','1460','1510','1530','1560','1590','1610','1620','1640','1660','1710','1760','1810','1860','1900','1910','1930','1960','1980','2000','2050','2060','2100','2110','2120','2140','2160','2180','2190','2200','2240','2280','2290','2320','2360','2370','2400','2430','2440','2470','2480','2510','2520','2550','2560','2590','2600','2650','2660','2680','2690','2700','2710','2720','2730','2740','2750','2760','2770','2780','2790','2800','2810','2820','2830','2840','2850','2860','2870','2880','2890','2900','2910','2920','2930','2940'))
SELECT o.iap_id, max(d.iap_id_name) name, max(d.iap_type2) t2, max(d.iap_type8) t8, count(*) orders, count(DISTINCT o.user_id) buyers, round(sum(pay_price),2) rev
FROM o JOIN p ON p.user_id=o.user_id LEFT JOIN v1090.dim_iap d ON d.iap_id=o.iap_id GROUP BY 1 ORDER BY 7 DESC LIMIT 400
