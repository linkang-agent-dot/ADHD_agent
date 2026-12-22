WITH w AS (SELECT * FROM (VALUES
 ('春节','2026-01-20','2026-01-27'),('深海','2026-06-24','2026-07-01')) t(p,s,e))
SELECT w.p,a.asset_id,a.change_type,try_cast(a.change_count AS bigint) single_qty,
 count(*) events,count(DISTINCT a.user_id) users,sum(try_cast(a.change_count AS bigint)) qty
FROM v1041.ods_user_asset a JOIN w ON a.partition_date BETWEEN w.s AND w.e
WHERE (a.partition_date BETWEEN '2026-01-20' AND '2026-01-27' OR a.partition_date BETWEEN '2026-06-24' AND '2026-07-01')
 AND a.reason_id='activity_exchange' AND a.reason_sub_id='21127700'
GROUP BY 1,2,3,4 ORDER BY 1,2,3,4
