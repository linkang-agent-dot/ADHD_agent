WITH o AS (SELECT server_id, user_id, iap_id, pay_price, created_at FROM v1090.ods_user_order
 WHERE partition_date BETWEEN '2026-11-22' AND '2026-11-30' AND created_at >= TIMESTAMP '2026-11-23 08:00:00' AND created_at < TIMESTAMP '2026-11-30 08:00:00'
   AND pay_status=1 AND actual_charge>0 AND server_id IN ('1170','1270','1310','1350','1390','1420','1440','1460','1510','1530','1560','1590','1610','1620','1640','1660','1710','1760','1810','1860','1900','1910','1930','1960','1980','2000','2050','2060','2100','2110','2120','2140','2160','2180','2190','2200','2240','2280','2290','2320','2360','2370','2400','2430','2440','2470','2480','2510','2520','2550','2560','2590','2600','2650','2660','2680','2690','2700','2710','2720','2730','2740','2750','2760','2770','2780','2790','2800','2810','2820','2830','2840','2850','2860','2870','2880','2890','2900','2910','2920','2930','2940')),
dig AS (SELECT user_id, max(server_id) sid, sum(change_count) used FROM v1090.ods_user_asset
        WHERE partition_date BETWEEN '2026-11-22' AND '2026-11-30' AND asset_id='Item_8501001' AND change_type='2' AND reason_id='dig_keys'
          AND server_id IN ('1170','1270','1310','1350','1390','1420','1440','1460','1510','1530','1560','1590','1610','1620','1640','1660','1710','1760','1810','1860','1900','1910','1930','1960','1980','2000','2050','2060','2100','2110','2120','2140','2160','2180','2190','2200','2240','2280','2290','2320','2360','2370','2400','2430','2440','2470','2480','2510','2520','2550','2560','2590','2600','2650','2660','2680','2690','2700','2710','2720','2730','2740','2750','2760','2770','2780','2790','2800','2810','2820','2830','2840','2850','2860','2870','2880','2890','2900','2910','2920','2930','2940') GROUP BY 1),
rec AS (SELECT user_id, sum(change_count) rec, min(created_at) rec_t, max(reason_sub_id) rec_sub, count(*) rec_n FROM v1090.ods_user_asset
        WHERE partition_date BETWEEN '2026-11-30' AND '2026-12-01' AND asset_id='Item_8501001' AND change_type='2'
          AND reason_id='item_op_activity_close_item_recycle' GROUP BY 1),
lv AS (SELECT user_id, max(try_cast(json_extract_scalar(attribute1,'$.levelId') AS integer)) maxlv FROM v1090.ods_user_activity
       WHERE partition_date BETWEEN '2026-11-22' AND '2026-11-30' AND activity_type='19' AND json_extract_scalar(attribute1,'$.activityCfgID')='108502' GROUP BY 1),
sc AS (SELECT user_id, max(activity_score) score, max(created_at) sc_t FROM v1090.ods_user_activity
       WHERE partition_date BETWEEN '2026-11-22' AND '2026-12-01' AND activity_type='3' AND json_extract_scalar(attribute1,'$.activityCfgID')='106031' GROUP BY 1),
bp AS (SELECT user_id, max(activity_step) bplv FROM v1090.ods_user_activity
       WHERE partition_date BETWEEN '2026-11-22' AND '2026-11-30' AND activity_type='5' AND json_extract_scalar(attribute1,'$.activityCfgID')='102278' GROUP BY 1),
ds AS (SELECT user_id, round(sum(pay_price),2) dig_spend, count(*) dig_orders,
         round(sum(CASE WHEN iap_id IN ('208501','208502','208503','208504','208505','208506','208507') THEN pay_price ELSE 0 END),2) s_chain,
         round(sum(CASE WHEN iap_id IN ('208511','208512','208513','208514','208515','208516','208517','208518','208519','208520','208521','208522','208523','208524','208525') THEN pay_price ELSE 0 END),2) s_ach,
         round(sum(CASE WHEN iap_id IN ('208561','208562') THEN pay_price ELSE 0 END),2) s_bp,
         max(CASE WHEN iap_id='208562' THEN 1 ELSE 0 END) bp_sup, max(CASE WHEN iap_id='208561' THEN 1 ELSE 0 END) bp_adv,
         round(sum(CASE WHEN iap_id IN ('800055','800056','800057','800058','800059') THEN pay_price ELSE 0 END),2) s_mixed
       FROM o WHERE iap_id IN ('208501','208502','208503','208504','208505','208506','208507','208511','208512','208513','208514','208515','208516','208517','208518','208519','208520','208521','208522','208523','208524','208525','208561','208562','13701','13702','13703','13704','13705','208531','208532','208533','800055','800056','800057','800058','800059') GROUP BY 1),
tot AS (SELECT user_id, max(server_id) sid, round(sum(pay_price),2) win_spend FROM o GROUP BY 1),
pre AS (SELECT user_id, round(sum(pay_price),2) pre_spend FROM v1090.ods_user_order
        WHERE created_at < TIMESTAMP '2026-11-23 08:00:00' AND pay_status=1 AND actual_charge>0 GROUP BY 1),
u AS (SELECT user_id FROM dig UNION SELECT user_id FROM ds)
SELECT u.user_id, coalesce(dig.sid,tot.sid) sid, coalesce(dig.used,0) used, coalesce(rec.rec,0) rec, rec.rec_t, rec.rec_sub, coalesce(lv.maxlv,0) maxlv,
       coalesce(sc.score,0) score, sc.sc_t, coalesce(bp.bplv,0) bplv,
       coalesce(ds.dig_spend,0) dig_spend, coalesce(ds.dig_orders,0) dig_orders, coalesce(s_chain,0) s_chain, coalesce(s_ach,0) s_ach, coalesce(s_bp,0) s_bp,
       coalesce(bp_sup,0) bp_sup, coalesce(bp_adv,0) bp_adv, coalesce(s_mixed,0) s_mixed,
       coalesce(tot.win_spend,0) win_spend, coalesce(pre.pre_spend,0) pre_spend
FROM u LEFT JOIN dig ON dig.user_id=u.user_id LEFT JOIN rec ON rec.user_id=u.user_id LEFT JOIN lv ON lv.user_id=u.user_id
LEFT JOIN sc ON sc.user_id=u.user_id LEFT JOIN bp ON bp.user_id=u.user_id LEFT JOIN ds ON ds.user_id=u.user_id
LEFT JOIN tot ON tot.user_id=u.user_id LEFT JOIN pre ON pre.user_id=u.user_id
