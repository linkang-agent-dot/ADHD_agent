WITH u(server_id,user_id,rnk) AS (VALUES ('2560','2475733',1),('2770','2699249',2),('2800','2729131',3),('2870','2788609',4),('2750','2684489',5),('2370','2167197',6),('2510','2362928',7),('2820','2743737',8),('2430','2193556',9),('2320','2090027',10),('2880','2802198',11),('1980','1781758',12),('1910','1691320',13),('2470','2299802',14),('2110','1870542',15),('2190','1960154',16),('1930','1719194',17),('2240','2038638',18),('2700','2639384',19),('1590','922506',20)) , m AS (SELECT r.rnk,o.server_id,o.user_id,o.created_at, o.event_id,split_part(z,'_',2) item,qty
 FROM v1090.ods_user_activity_result o JOIN u r ON o.server_id=r.server_id AND o.user_id=r.user_id
 CROSS JOIN UNNEST(try(cast(json_parse(o.reward) AS map(varchar,bigint)))) t(z,qty)
 WHERE o.partition_date BETWEEN '2026-11-12' AND '2026-11-15' AND o.created_at >= TIMESTAMP '2026-11-13 08:00:00' AND o.created_at < TIMESTAMP '2026-11-14 08:00:00' AND try(json_extract_scalar(o.attribute1,'$.activityCfgID'))='101047'),
 a AS (SELECT o.server_id,o.user_id,o.created_at,o.asset_id,o.reason_id,try_cast(o.change_count as bigint) qty
 FROM v1090.ods_user_asset o JOIN u r ON o.server_id=r.server_id AND o.user_id=r.user_id
 WHERE o.partition_date BETWEEN '2026-11-12' AND '2026-11-15' AND o.created_at >= TIMESTAMP '2026-11-13 08:00:00' AND o.created_at < TIMESTAMP '2026-11-14 08:00:00' AND o.change_type='1' AND o.reason_id IN ('activity_reward','activity_crafting_reward'))
 SELECT count(*) rows_seen,count(distinct rnk) players,
 count_if(ordinary>0) ordinary_only_evidence,count_if(gameplay>0) overlaps_main_reason
 FROM (SELECT m.rnk,m.event_id,m.item,
 count_if(a.reason_id='activity_reward') ordinary,count_if(a.reason_id='activity_crafting_reward') gameplay 
 FROM m LEFT JOIN a ON m.server_id=a.server_id AND m.user_id=a.user_id AND concat('Item_',m.item)=a.asset_id
 AND m.qty=a.qty AND abs(date_diff('millisecond',m.created_at,a.created_at))<=200 GROUP BY 1,2,3)
