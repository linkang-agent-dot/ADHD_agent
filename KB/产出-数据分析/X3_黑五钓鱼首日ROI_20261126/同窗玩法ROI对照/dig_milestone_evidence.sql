WITH u(server_id,user_id,rnk) AS (VALUES ('2650','2561597',1),('1390','650435',2),('2050','1827009',3),('2370','2117087',4),('1170','55592',5),('1660','1206917',6),('1910','1682265',7),('2650','2563383',8),('2660','2558817',9),('2290','2003684',10),('2730','2669473',11),('2110','1870822',12),('1910','1687265',13),('1910','1705255',14),('2510','2362928',15),('2550','2458023',16),('1530','783200',17),('2870','2788609',18),('2880','2810493',19),('1270','315767',20)) , m AS (SELECT r.rnk,o.server_id,o.user_id,o.created_at, o.event_id,split_part(z,'_',2) item,qty
 FROM v1090.ods_user_activity_result o JOIN u r ON o.server_id=r.server_id AND o.user_id=r.user_id
 CROSS JOIN UNNEST(try(cast(json_parse(o.reward) AS map(varchar,bigint)))) t(z,qty)
 WHERE o.partition_date BETWEEN '2026-11-22' AND '2026-11-25' AND o.created_at >= TIMESTAMP '2026-11-23 08:00:00' AND o.created_at < TIMESTAMP '2026-11-24 08:00:00' AND try(json_extract_scalar(o.attribute1,'$.activityCfgID'))='108502'),
 a AS (SELECT o.server_id,o.user_id,o.created_at,o.asset_id,o.reason_id,try_cast(o.change_count as bigint) qty
 FROM v1090.ods_user_asset o JOIN u r ON o.server_id=r.server_id AND o.user_id=r.user_id
 WHERE o.partition_date BETWEEN '2026-11-22' AND '2026-11-25' AND o.created_at >= TIMESTAMP '2026-11-23 08:00:00' AND o.created_at < TIMESTAMP '2026-11-24 08:00:00' AND o.change_type='1' AND o.reason_id IN ('activity_reward','dig_keys_reward'))
 SELECT count(*) rows_seen,count(distinct rnk) players,
 count_if(ordinary>0) ordinary_only_evidence,count_if(gameplay>0) overlaps_main_reason
 FROM (SELECT m.rnk,m.event_id,m.item,
 count_if(a.reason_id='activity_reward') ordinary,count_if(a.reason_id='dig_keys_reward') gameplay 
 FROM m LEFT JOIN a ON m.server_id=a.server_id AND m.user_id=a.user_id AND concat('Item_',m.item)=a.asset_id
 AND m.qty=a.qty AND abs(date_diff('millisecond',m.created_at,a.created_at))<=200 GROUP BY 1,2,3)
