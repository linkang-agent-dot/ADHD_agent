WITH raw_orders AS (
 SELECT *,row_number() OVER(PARTITION BY server_id,user_id,COALESCE(NULLIF(order_id,''),concat(cast(created_at AS varchar),':',iap_id,':',cast(pay_price AS varchar))) ORDER BY etl_time DESC) rn
 FROM iceberg.v1090.ods_user_order WHERE partition_date>='2026-10-24' AND partition_date<='2026-10-29' AND created_at>=TIMESTAMP '2026-10-24 08:00:00' AND created_at<=TIMESTAMP '2026-10-29 07:59:59' AND server_id IN ('1170','1270','1310','1350','1390','1420','1440','1460','1510','1530','1560','1590','1610','1620','1640','1660','1710','1760','1810','1860','1900','1910','1930','1960','1980','2000','2010','2030','2040','2050','2060','2080','2100','2110','2120','2140','2160','2180','2190','2200','2220','2240','2260','2280','2290','2300','2320','2340','2360','2370','2380','2400','2420','2430','2440','2450','2460','2470','2480','2490','2500','2510','2520','2530','2540','2550','2560','2570','2580','2590','2600','2610','2620','2630','2760','2770','2780','2790','2800','2810','2820','2830') AND pay_status=1
), orders AS (
 SELECT server_id,user_id,created_at,cast(pay_price AS double) all_usd,
 CASE WHEN iap_id IN ('130104','130103','280002','2801111','2801112','2801110','800040','2801109','2801108','13020','280005','207104','800041','280004','207106','800042','207108','800035','207130','207112','2801107','13019','207110','800036','800039','800037','800038','13018','211159','13039','13017','211156') THEN cast(pay_price AS double) ELSE 0.0 END line_usd,
 CASE WHEN iap_id IN ('130104','130103','280002','2801111','2801112','2801110','800040','2801109','2801108','13020','280005','207104','800041','280004','207106','800042','207108','800035','207130','207112','2801107','13019','207110','800036','800039','800037','800038','13018','211159','13039','13017','211156') THEN 1 ELSE 0 END line_orders
 FROM raw_orders WHERE rn=1
), dice AS (
 SELECT server_id,user_id,created_at,sum(change_count) dice
 FROM iceberg.v1090.ods_user_asset WHERE partition_date>='2026-10-24' AND partition_date<='2026-10-29' AND created_at>=TIMESTAMP '2026-10-24 08:00:00' AND created_at<=TIMESTAMP '2026-10-29 07:59:59' AND server_id IN ('1170','1270','1310','1350','1390','1420','1440','1460','1510','1530','1560','1590','1610','1620','1640','1660','1710','1760','1810','1860','1900','1910','1930','1960','1980','2000','2010','2030','2040','2050','2060','2080','2100','2110','2120','2140','2160','2180','2190','2200','2220','2240','2260','2280','2290','2300','2320','2340','2360','2370','2380','2400','2420','2430','2440','2450','2460','2470','2480','2490','2500','2510','2520','2530','2540','2550','2560','2570','2580','2590','2600','2610','2620','2630','2760','2770','2780','2790','2800','2810','2820','2830')
 AND asset_id IN ('Item_1057','Item_1058') AND change_type='2' AND reason_id='activity_voyage'
 GROUP BY 1,2,3
), stream AS (
 SELECT server_id,user_id,created_at,sum(dice) dice,sum(line_usd) line_usd,sum(all_usd) all_usd,sum(line_orders) line_orders
 FROM (
 SELECT server_id,user_id,created_at,dice,0.0 line_usd,0.0 all_usd,0 line_orders FROM dice
 UNION ALL SELECT server_id,user_id,created_at,0 dice,line_usd,all_usd,line_orders FROM orders
 ) GROUP BY 1,2,3
), running AS (
 SELECT *,sum(dice) OVER w cum_dice,sum(line_usd) OVER w cum_line_usd,
 sum(all_usd) OVER w cum_all_usd,sum(line_orders) OVER w cum_line_orders,
 sum(all_usd) OVER(PARTITION BY server_id,user_id) end_all_usd,
 sum(line_usd) OVER(PARTITION BY server_id,user_id) end_line_usd
 FROM stream WINDOW w AS(PARTITION BY server_id,user_id ORDER BY created_at ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
), reaches AS (
 SELECT server_id,user_id,threshold,min(created_at) reach_at,
 min_by(cum_line_usd,created_at) reach_usd,min_by(cum_all_usd,created_at) reach_all_usd,
 min_by(cum_line_orders,created_at) reach_orders,max(end_all_usd) end_all_usd,max(end_line_usd) end_line_usd
 FROM running CROSS JOIN (VALUES 20,50,100,150,250,350,500,600,700,1000,1500,1800) t(threshold)
 WHERE cum_dice>=threshold GROUP BY 1,2,3
)
SELECT threshold,count(*) reached_users,count_if(reach_usd>0) line_buyers,
count_if(end_all_usd>0) period_payers_reached,sum(reach_usd) revenue_before_reach,
avg(reach_usd) mean_usd,approx_percentile(reach_usd,0.5) p50_usd,approx_percentile(reach_usd,0.9) p90_usd,
avg(reach_usd) FILTER(WHERE reach_usd>0) paid_mean_usd,
approx_percentile(reach_usd,0.5) FILTER(WHERE reach_usd>0) paid_p50_usd,
approx_percentile(reach_usd,0.9) FILTER(WHERE reach_usd>0) paid_p90_usd,
max(reach_usd) max_usd,count_if(reach_orders>1) repeat_buyers,
avg(end_line_usd) end_line_mean_usd,avg(reach_all_usd) all_game_mean_usd,
min(reach_at) first_reach,max(reach_at) last_reach
FROM reaches GROUP BY 1 ORDER BY 1