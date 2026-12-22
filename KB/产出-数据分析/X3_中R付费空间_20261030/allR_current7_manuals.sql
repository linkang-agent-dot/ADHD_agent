WITH snapshot_day AS (
      SELECT max(partition_date) d FROM iceberg.v1090.dl_user_rlevel_all_info
      WHERE partition_date <= '2026-10-22'
    ), rl AS (
      SELECT user_id, max(CASE rlevel WHEN 'zhongR' THEN '中R' WHEN 'daR' THEN '大R'
        WHEN 'chaoR' THEN '超R' WHEN 'xiaoR' THEN '小R' ELSE '非R' END) rb
      FROM iceberg.v1090.dl_user_rlevel_all_info
      WHERE partition_date=(SELECT d FROM snapshot_day) GROUP BY user_id
    ), lt AS (
      SELECT user_id, sum(CASE WHEN currency_type='usd' THEN actual_charge ELSE pay_price END) ltv
      FROM iceberg.v1090.ods_user_order WHERE pay_status=1 AND partition_date<='2026-10-22' GROUP BY user_id
    ), levels AS (
      SELECT coalesce(rl.user_id,lt.user_id) user_id, coalesce(rl.rb,
        CASE WHEN lt.ltv>=1500 THEN '超R' WHEN lt.ltv>=500 THEN '大R'
          WHEN lt.ltv>=50 THEN '中R' WHEN lt.ltv>0 THEN '小R' ELSE '非R' END) rb,
        CASE WHEN rl.user_id IS NULL THEN 'ltv_fallback' ELSE 'snapshot' END level_source
      FROM rl FULL OUTER JOIN lt ON rl.user_id=lt.user_id
    ), purchases AS (
      SELECT o.*, l.rb,l.level_source,
        CASE WHEN try_cast(o.server_id AS integer) IN (1170,1270,1310,1350,1390,1400,1420,1440,1460,1510,1530,1560,1570,1590,1610,1620,1640,1660,1710,1760,1810,1860,1900,1910,1920,1930,1940,1950,1960,1970,1980,1990,2000,2010,2020,2030,2040,2050,2060,2070,2080,2090,2100,2110,2120,2130,2140,2150,2160,2170,2180,2190,2200,2210,2220,2230,2240,2250,2260,2270,2280,2290,2300,2310,2320,2330,2340,2350,2360,2370,2380,2390,2400,2410,2420,2430,2440,2450,2460,2470,2480,2490,2500,2510,2520,2530,2540,2550,2560,2570,2580,2590,2600,2610,2620,2630) THEN 'legacy96' ELSE 'other' END server_scope
      FROM iceberg.v1090.ods_user_order o LEFT JOIN levels l ON o.user_id=l.user_id
      WHERE o.partition_date BETWEEN '2026-10-23' AND '2026-10-30'
        AND o.created_at>=TIMESTAMP '2026-10-23 08:00:00' AND o.created_at<TIMESTAMP '2026-10-30 08:00:00'
        AND o.pay_status=1 AND o.actual_charge>0
    ) SELECT coalesce(rb,'非R') rb,iap_id,round(pay_price,2) price,count(distinct user_id) buyers,count(*) orders,round(sum(pay_price),2) gmv FROM purchases WHERE iap_id IN ('130002','130003','130004','130005','130006','130007','130008','130009','130010','130011','130012','130013','130014','130015','130016','130017','130018','130019','130020','130021','130022','130023','130024','130025','130026','130027','130028','130029','130030','130031','130032','130033','130034','130035','130036','130037','130038','130039','130040','130041','130042','130043','130046','130047','130048','130050','130051','130052','130053','130054','130055','130056','130057','130058','130059','130060','130061','130062','130068','130069','130070','130071','130072','130073','130074','130075','130076','130077','130084','130085','130101','130102','130103','130104','130105','130106','130107','130108','130114','130115','130116','130117','130118','130119','130120','130121','130122','130123','130190','130191','140000','140001','920116','920117','939101','939102','939103','2026016','2026017','2026018','2026019','208561','208562','220001','220003','220004','220005','220006','220007','220008','231501','231502','231503','231504','705001','705002') GROUP BY 1,2,3