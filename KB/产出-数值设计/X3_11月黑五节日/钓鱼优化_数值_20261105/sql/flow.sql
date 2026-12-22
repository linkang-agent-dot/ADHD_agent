-- 精确两个8天活动窗；资产流向，不将 reason 名称擅自等同免费/付费。
WITH w AS (SELECT * FROM (VALUES
 ('春节','2026-01-20','2026-01-27'),('深海','2026-06-24','2026-07-01')) t(p,s,e))
SELECT w.p,a.asset_id,a.change_type,a.reason_id,coalesce(a.reason_sub_id,'') reason_sub_id,
 count(*) events,count(DISTINCT a.user_id) users,sum(try_cast(a.change_count AS bigint)) qty
FROM v1041.ods_user_asset a JOIN w ON a.partition_date BETWEEN w.s AND w.e
WHERE (a.partition_date BETWEEN '2026-01-20' AND '2026-01-27' OR a.partition_date BETWEEN '2026-06-24' AND '2026-07-01')
 AND a.asset_id IN ('11112833','11112840')
GROUP BY 1,2,3,4,5 ORDER BY 1,2,3,4,5
