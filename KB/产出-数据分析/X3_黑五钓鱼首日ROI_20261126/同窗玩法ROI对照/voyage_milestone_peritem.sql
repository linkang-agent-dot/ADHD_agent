WITH u(server_id,user_id,rnk) AS (VALUES ('1860','1566174',1),('2560','2475733',2),('1660','1158863',3),('1620','1044041',4),('2930','2869295',5),('1930','1719194',6),('2660','2566967',7),('2850','2774917',8),('2850','2772181',9),('2700','2639384',10),('2650','2542610',11),('2790','2721681',12),('2190','1935619',13),('2510','2362928',14),('1390','650435',15),('1910','1705255',16),('1980','1781758',17),('2140','1947803',18),('1660','1198400',19),('2370','2135705',20)) , m AS (SELECT r.rnk,o.server_id,o.user_id,o.created_at, o.event_id,split_part(z,'_',2) item,qty
 FROM v1090.ods_user_activity_result o JOIN u r ON o.server_id=r.server_id AND o.user_id=r.user_id
 CROSS JOIN UNNEST(try(cast(json_parse(o.reward) AS map(varchar,bigint)))) t(z,qty)
 WHERE o.partition_date BETWEEN '2026-11-24' AND '2026-11-27' AND o.created_at >= TIMESTAMP '2026-11-25 08:00:00' AND o.created_at < TIMESTAMP '2026-11-26 08:00:00' AND try(json_extract_scalar(o.attribute1,'$.activityCfgID'))='102817'),
 a AS (SELECT o.server_id,o.user_id,o.created_at,o.asset_id,o.reason_id,try_cast(o.change_count as bigint) qty
 FROM v1090.ods_user_asset o JOIN u r ON o.server_id=r.server_id AND o.user_id=r.user_id
 WHERE o.partition_date BETWEEN '2026-11-24' AND '2026-11-27' AND o.created_at >= TIMESTAMP '2026-11-25 08:00:00' AND o.created_at < TIMESTAMP '2026-11-26 08:00:00' AND o.change_type='1' AND o.reason_id IN ('activity_reward','activity_voyage_reward'))
 SELECT item, count(*) rows_seen,count(distinct rnk) players,
 count_if(ordinary>0) ordinary_only_evidence,count_if(gameplay>0) overlaps_main_reason
 FROM (SELECT m.rnk,m.event_id,m.item,
 count_if(a.reason_id='activity_reward') ordinary,count_if(a.reason_id='activity_voyage_reward') gameplay 
 FROM m LEFT JOIN a ON m.server_id=a.server_id AND m.user_id=a.user_id AND concat('Item_',m.item)=a.asset_id
 AND m.qty=a.qty AND abs(date_diff('millisecond',m.created_at,a.created_at))<=200 GROUP BY 1,2,3) GROUP BY item ORDER BY item
