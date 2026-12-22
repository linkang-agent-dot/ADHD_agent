WITH w AS (SELECT * FROM (VALUES
 ('春节','2026-01-20','2026-01-27','2025-12-21'),('深海','2026-06-24','2026-07-01','2026-05-25')) t(p,s,e,b)),
sv AS (SELECT DISTINCT w.p,a.server_id FROM v1041.ods_user_asset a JOIN w ON a.partition_date BETWEEN w.s AND w.e
 WHERE (a.partition_date BETWEEN '2026-01-20' AND '2026-01-27' OR a.partition_date BETWEEN '2026-06-24' AND '2026-07-01')
 AND a.asset_id='11112833' AND a.change_type='2' AND a.reason_id='fishing_drop'),
pre AS (SELECT w.p,o.user_id,sum(o.pay_price) pay FROM v1041.ods_user_order o JOIN w ON o.partition_date>=w.b AND o.partition_date<w.s
 WHERE o.pay_status=1 AND (o.partition_date BETWEEN '2025-12-21' AND '2026-01-19' OR o.partition_date BETWEEN '2026-05-25' AND '2026-06-23') GROUP BY 1,2),
cur AS (SELECT DISTINCT w.p,o.user_id FROM v1041.ods_user_order o JOIN w ON o.partition_date BETWEEN w.s AND w.e JOIN sv ON sv.p=w.p AND sv.server_id=o.server_id
 WHERE o.pay_status=1 AND (o.partition_date BETWEEN '2026-01-20' AND '2026-01-27' OR o.partition_date BETWEEN '2026-06-24' AND '2026-07-01')),
u AS (SELECT cur.p,cur.user_id,CASE WHEN coalesce(pre.pay,0)>=1000 THEN '1超R' WHEN pre.pay>=200 THEN '2大R' WHEN pre.pay>=50 THEN '3中R' WHEN pre.pay>0 THEN '4小R' ELSE '5免费' END r
 FROM cur LEFT JOIN pre ON cur.p=pre.p AND cur.user_id=pre.user_id)
SELECT p,r,count(*) all_game_payers,(SELECT count(*) FROM sv WHERE sv.p=u.p) observed_servers FROM u GROUP BY 1,2 ORDER BY 1,2
