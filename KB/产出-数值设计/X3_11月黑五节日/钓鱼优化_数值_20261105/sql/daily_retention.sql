WITH w AS (SELECT * FROM (VALUES
 ('春节','2026-01-20','2026-01-27'),('深海','2026-06-24','2026-07-01')) t(p,s,e)),
ad AS (
 SELECT w.p,a.user_id,a.partition_date d,sum(try_cast(a.change_count AS bigint)) bait
 FROM v1041.ods_user_asset a JOIN w ON a.partition_date BETWEEN w.s AND w.e
 WHERE (a.partition_date BETWEEN '2026-01-20' AND '2026-01-27' OR a.partition_date BETWEEN '2026-06-24' AND '2026-07-01')
 AND a.asset_id='11112833' AND a.change_type='2' AND a.reason_id='fishing_drop'
 GROUP BY 1,2,3),
u AS (SELECT p,user_id,min(d) first_d,count(*) active_days,sum(bait) bait FROM ad GROUP BY 1,2),
d0 AS (SELECT ad.p,count(*) n FROM ad JOIN w ON ad.p=w.p AND ad.d=w.s GROUP BY 1)
SELECT ad.p,ad.d,count(*) users,sum(ad.bait) bait,
 count_if(u.first_d=ad.d) new_fishers,
 count_if(u.first_d=w.s) d0_returners,max(d0.n) d0_cohort,
 avg(u.active_days) active_days_of_todays_users
FROM ad JOIN u ON ad.p=u.p AND ad.user_id=u.user_id JOIN w ON ad.p=w.p JOIN d0 ON ad.p=d0.p
GROUP BY 1,2 ORDER BY 1,2
