WITH u(server_id,user_id,rnk) AS (VALUES ('2650','2561597',1),('1390','650435',2),('2050','1827009',3),('2370','2117087',4),('1170','55592',5),('1660','1206917',6),('1910','1682265',7),('2650','2563383',8),('2660','2558817',9),('2290','2003684',10),('2730','2669473',11),('2110','1870822',12),('1910','1687265',13),('1910','1705255',14),('2510','2362928',15),('2550','2458023',16),('1530','783200',17),('2870','2788609',18),('2880','2810493',19),('1270','315767',20)), src AS (
 SELECT u.rnk,o.asset_id,o.created_at,coalesce(o.event_id,'') event_id,o.change_type,
 o.reason_id,o.reason_sub_id, try_cast(o.change_count AS bigint) qty,try_cast(o.balance AS bigint) bal
 FROM v1090.ods_user_asset o JOIN u ON o.server_id=u.server_id AND o.user_id=u.user_id WHERE o.partition_date BETWEEN '2026-11-22' AND '2026-11-25' AND o.created_at >= TIMESTAMP '2026-11-23 08:00:00' AND o.created_at < TIMESTAMP '2026-11-24 08:00:00' AND o.asset_id IN ('Item_8501001')
 AND o.change_type IN ('1','2') ) SELECT rnk,asset_id,min_by(bal-IF(change_type='1',qty,-qty),ROW(created_at,event_id)) opening,
 max_by(bal,ROW(created_at,event_id)) end_balance,sum(IF(change_type='1',qty,-qty)) net,
 sum(qty) FILTER(WHERE change_type='2' AND reason_id='dig_keys') used,
 sum(qty) FILTER(WHERE change_type='1') added,count(*) events,count_if(bal IS NULL) missing_balance
 FROM src GROUP BY 1,2 ORDER BY 1,2
