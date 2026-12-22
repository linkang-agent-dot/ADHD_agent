-- 每期按「最高鱼竿」分组：人数、R 级、是否顺序买（买了高档是否也买了全部低档）、首日买比例、钓鱼消耗鱼饵、钓鱼总付费
WITH w AS (SELECT * FROM (VALUES ('春节','2026-01-20','2026-01-27','2025-12-21'),('深海','2026-06-24','2026-07-01','2026-05-25')) t(p,s,e,b)),
part AS (SELECT w.p, a.user_id, sum(TRY_CAST(a.change_count AS bigint)) bait FROM v1041.ods_user_asset a JOIN w ON a.partition_date BETWEEN w.s AND w.e
  WHERE a.asset_id='11112833' AND a.change_type='2' AND a.reason_id='fishing_drop'
    AND (a.partition_date BETWEEN '2026-01-20' AND '2026-01-27' OR a.partition_date BETWEEN '2026-06-24' AND '2026-07-01') GROUP BY 1,2),
pre AS (SELECT w.p, o.user_id, sum(o.pay_price) pay FROM v1041.ods_user_order o JOIN w ON o.partition_date >= w.b AND o.partition_date < w.s
  WHERE o.pay_status=1 AND (o.partition_date BETWEEN '2025-12-21' AND '2026-01-19' OR o.partition_date BETWEEN '2026-05-25' AND '2026-06-23') GROUP BY 1,2),
ord AS (SELECT w.p, o.user_id,
    max(IF(split_part(o.iap_id,'_',1) BETWEEN '2013450061' AND '2013450065', CAST(split_part(o.iap_id,'_',1) AS bigint)-2013450059, 1)) rod,
    count(DISTINCT IF(split_part(o.iap_id,'_',1) BETWEEN '2013450061' AND '2013450065', split_part(o.iap_id,'_',1))) nrod,
    sum(IF(split_part(o.iap_id,'_',1) BETWEEN '2013450061' AND '2013450065', o.pay_price, 0)) rodrev,
    min(IF(split_part(o.iap_id,'_',1) BETWEEN '2013450061' AND '2013450065', o.partition_date)) rodday,
    sum(o.pay_price) fishrev
  FROM v1041.ods_user_order o JOIN w ON o.partition_date BETWEEN w.s AND w.e
  WHERE o.pay_status=1 AND split_part(o.iap_id,'_',1) BETWEEN '2013450053' AND '2013450075'
    AND (o.partition_date BETWEEN '2026-01-20' AND '2026-01-27' OR o.partition_date BETWEEN '2026-06-24' AND '2026-07-01') GROUP BY 1,2)
SELECT pt.p, coalesce(ord.rod,1) rod,
  CASE WHEN coalesce(pre.pay,0)>=1000 THEN '1超R' WHEN pre.pay>=200 THEN '2大R' WHEN pre.pay>=50 THEN '3中R' WHEN pre.pay>0 THEN '4小R' ELSE '5免费' END r,
  count(*) users, count_if(ord.nrod = ord.rod-1) seq, count_if(ord.rodday = w.s) d0,
  sum(pt.bait) bait, approx_percentile(pt.bait, 0.5) bait_p50, sum(coalesce(ord.fishrev,0)) fishrev, sum(coalesce(ord.rodrev,0)) rodrev, count_if(ord.fishrev>0) payers
FROM part pt JOIN w ON w.p=pt.p LEFT JOIN ord ON ord.p=pt.p AND ord.user_id=pt.user_id LEFT JOIN pre ON pre.p=pt.p AND pre.user_id=pt.user_id
GROUP BY 1,2,3 ORDER BY 1,2,3
