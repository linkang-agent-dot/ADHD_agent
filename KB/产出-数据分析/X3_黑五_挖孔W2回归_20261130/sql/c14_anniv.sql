WITH o AS (SELECT server_id, user_id, iap_id, pay_price FROM v1090.ods_user_order
  WHERE partition_date BETWEEN '2026-09-27' AND '2026-10-05' AND created_at >= TIMESTAMP '2026-09-28 08:00:00' AND created_at < TIMESTAMP '2026-10-05 08:00:00'
    AND pay_status=1 AND actual_charge>0 AND user_id<>'2105947'),
srv AS (SELECT DISTINCT server_id FROM v1090.ods_user_activity WHERE partition_date BETWEEN '2026-09-27' AND '2026-10-05'
        AND activity_type='19' AND json_extract_scalar(attribute1,'$.activityCfgID')='108501')
SELECT CASE WHEN o.server_id IN ('1170','1270','1310','1350','1390','1420','1440','1460','1510','1530','1560','1590','1610','1620','1640','1660','1710','1760','1810','1860','1900','1910','1930','1960','1980','2000','2050','2060','2100','2110','2120','2140','2160','2180','2190','2200','2240','2280','2290','2320','2360','2370','2400','2430','2440','2470','2480','2510','2520','2550','2560','2590','2600','2650','2660','2680','2690','2700','2710','2720','2730','2740','2750','2760','2770','2780','2790','2800','2810','2820','2830','2840','2850','2860','2870','2880','2890','2900','2910','2920','2930','2940') THEN 'common82' ELSE 'other' END seg,
  count(DISTINCT o.server_id) servers, count(DISTINCT o.user_id) payers, round(sum(pay_price),2) rev,
  count(DISTINCT CASE WHEN iap_id IN ('208501','208502','208503','208504','208505','208506','208507','208511','208512','208513','208514','208515','208516','208517','208518','208519','208520','208521','208522','208523','208524','208525','208561','208562','13701','13702','13703','13704','13705','208531','208532','208533','2108501') THEN o.user_id END) dig_buyers,
  round(sum(CASE WHEN iap_id IN ('208501','208502','208503','208504','208505','208506','208507','208511','208512','208513','208514','208515','208516','208517','208518','208519','208520','208521','208522','208523','208524','208525','208561','208562','13701','13702','13703','13704','13705','208531','208532','208533','2108501') THEN pay_price ELSE 0 END),2) dig_rev,
  round(sum(CASE WHEN iap_id IN ('208501','208502','208503','208504','208505','208506','208507') THEN pay_price ELSE 0 END),2) chain,
  round(sum(CASE WHEN iap_id IN ('208511','208512','208513','208514','208515','208516','208517','208518','208519','208520','208521','208522','208523','208524','208525') THEN pay_price ELSE 0 END),2) ach,
  round(sum(CASE WHEN iap_id IN ('208561','208562') THEN pay_price ELSE 0 END),2) bp,
  count(DISTINCT CASE WHEN iap_id IN ('208561','208562') THEN o.user_id END) bp_buyers
FROM o WHERE o.server_id IN (SELECT server_id FROM srv) GROUP BY 1
