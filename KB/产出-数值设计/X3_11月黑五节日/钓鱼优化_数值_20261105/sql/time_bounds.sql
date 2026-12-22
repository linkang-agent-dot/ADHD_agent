WITH w AS (SELECT * FROM (VALUES
 ('春节','2026-01-20','2026-01-27'),('深海','2026-06-24','2026-07-01')) t(p,s,e))
SELECT w.p,min(a.created_at) first_bait_use,max(a.created_at) last_bait_use,
 min(a.event_start_time) event_start_min,max(a.event_start_time) event_start_max,
 count(DISTINCT a.server_id) servers
FROM v1041.ods_user_asset a JOIN w ON a.partition_date BETWEEN w.s AND w.e
WHERE (a.partition_date BETWEEN '2026-01-20' AND '2026-01-27' OR a.partition_date BETWEEN '2026-06-24' AND '2026-07-01')
 AND a.asset_id='11112833' AND a.change_type='2' AND a.reason_id='fishing_drop'
GROUP BY 1 ORDER BY 1
