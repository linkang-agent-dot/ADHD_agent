WITH u(server_id,user_id,rnk) AS (VALUES ('1860','1566174',1),('2560','2475733',2),('1660','1158863',3),('1620','1044041',4),('2930','2869295',5),('1930','1719194',6),('2660','2566967',7),('2850','2774917',8),('2850','2772181',9),('2700','2639384',10),('2650','2542610',11),('2790','2721681',12),('2190','1935619',13),('2510','2362928',14),('1390','650435',15),('1910','1705255',16),('1980','1781758',17),('2140','1947803',18),('1660','1198400',19),('2370','2135705',20)), src AS (
 SELECT u.rnk,o.asset_id,o.created_at,coalesce(o.event_id,'') event_id,o.change_type,
 o.reason_id,o.reason_sub_id, try_cast(o.change_count AS bigint) qty,try_cast(o.balance AS bigint) bal
 FROM v1090.ods_user_asset o JOIN u ON o.server_id=u.server_id AND o.user_id=u.user_id WHERE o.partition_date BETWEEN '2026-11-24' AND '2026-11-27' AND o.created_at >= TIMESTAMP '2026-11-25 08:00:00' AND o.created_at < TIMESTAMP '2026-11-26 08:00:00' AND o.asset_id IN ('Item_1057','Item_1058')
 AND o.change_type IN ('1','2') ) SELECT rnk,asset_id,min_by(bal-IF(change_type='1',qty,-qty),ROW(created_at,event_id)) opening,
 max_by(bal,ROW(created_at,event_id)) end_balance,sum(IF(change_type='1',qty,-qty)) net,
 sum(qty) FILTER(WHERE change_type='2' AND reason_id='activity_voyage') used,
 sum(qty) FILTER(WHERE change_type='1') added,count(*) events,count_if(bal IS NULL) missing_balance
 FROM src GROUP BY 1,2 ORDER BY 1,2
