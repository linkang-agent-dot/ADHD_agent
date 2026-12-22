-- created_at已是北京时间；实测两窗均08:00开关。按08点切行为日；day7为边界残余，不是完整第8天。
WITH w AS (SELECT * FROM (VALUES
 ('春节','2026-01-20','2026-01-27',timestamp '2026-01-20 08:00:00'),
 ('深海','2026-06-24','2026-07-01',timestamp '2026-06-24 08:00:00')) t(p,s,e,start_at)),
ad AS (SELECT w.p,a.user_id,cast(floor(date_diff('second',w.start_at,a.created_at)/86400.0) AS integer) day,
 sum(try_cast(a.change_count AS bigint)) bait
 FROM v1041.ods_user_asset a JOIN w ON a.partition_date BETWEEN w.s AND w.e
 WHERE (a.partition_date BETWEEN '2026-01-20' AND '2026-01-27' OR a.partition_date BETWEEN '2026-06-24' AND '2026-07-01')
 AND a.asset_id='11112833' AND a.change_type='2' AND a.reason_id='fishing_drop' GROUP BY 1,2,3),
u AS (SELECT p,user_id,min(day) first_day,count(*) days FROM ad GROUP BY 1,2),
d0 AS (SELECT p,count(*) n FROM ad WHERE day=0 GROUP BY 1)
SELECT ad.p,ad.day,count(*) users,sum(ad.bait) bait,count_if(u.first_day=ad.day) new_fishers,
 count_if(u.first_day=0) d0_returners,max(d0.n) d0_cohort
FROM ad JOIN u ON u.p=ad.p AND u.user_id=ad.user_id JOIN d0 ON d0.p=ad.p
GROUP BY 1,2 ORDER BY 1,2
