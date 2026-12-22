WITH w AS (SELECT * FROM (VALUES
 ('春节','2026-01-20','2026-01-27','2025-12-21'),('深海','2026-06-24','2026-07-01','2026-05-25')) t(p,s,e,b)),
a AS (
 SELECT w.p,a.user_id,max(a.server_id) sid,
 sum(IF(a.asset_id='11112833' AND a.change_type='2' AND a.reason_id='fishing_drop',try_cast(a.change_count AS bigint),0)) bait,
 count(DISTINCT IF(a.asset_id='11112833' AND a.change_type='2' AND a.reason_id='fishing_drop',a.partition_date)) days,
 sum(IF(a.asset_id='11112840' AND a.change_type='1',try_cast(a.change_count AS bigint),0)) coin_in,
 sum(IF(a.asset_id='11112840' AND a.change_type='1' AND a.reason_id='fishing_trade',try_cast(a.change_count AS bigint),0)) trade_in,
 sum(IF(a.asset_id='11112840' AND a.change_type='2' AND a.reason_id='activity_exchange',try_cast(a.change_count AS bigint),0)) exchange_out
 FROM v1041.ods_user_asset a JOIN w ON a.partition_date BETWEEN w.s AND w.e
 WHERE (a.partition_date BETWEEN '2026-01-20' AND '2026-01-27' OR a.partition_date BETWEEN '2026-06-24' AND '2026-07-01')
 AND a.asset_id IN ('11112833','11112840') GROUP BY 1,2),
pre AS (SELECT w.p,o.user_id,sum(o.pay_price) pay FROM v1041.ods_user_order o
 JOIN w ON o.partition_date >= w.b AND o.partition_date < w.s
 WHERE o.pay_status=1 AND (o.partition_date BETWEEN '2025-12-21' AND '2026-01-19' OR o.partition_date BETWEEN '2026-05-25' AND '2026-06-23') GROUP BY 1,2),
ord AS (SELECT w.p,o.user_id,sum(o.pay_price) rev,count(*) n,
 max(IF(split_part(o.iap_id,'_',1) IN ('2013450061','2013450062','2013450063','2013450064','2013450065'),cast(split_part(o.iap_id,'_',1) AS bigint)-2013450059,1)) rod
 FROM v1041.ods_user_order o JOIN w ON o.partition_date BETWEEN w.s AND w.e
 WHERE o.pay_status=1 AND split_part(o.iap_id,'_',1) IN
 ('2013450053','2013450054','2013450055','2013450056','2013450057','2013450058','2013450059','2013450060',
  '2013450061','2013450062','2013450063','2013450064','2013450065','2013450066','2013450067','2013450068',
  '2013450069','2013450070','2013450071','2013450072','2013450073','2013450074','2013450075')
 AND (o.partition_date BETWEEN '2026-01-20' AND '2026-01-27' OR o.partition_date BETWEEN '2026-06-24' AND '2026-07-01') GROUP BY 1,2),
u AS (SELECT a.*,coalesce(ord.rev,0) rev,coalesce(ord.n,0) n,coalesce(ord.rod,1) rod,
 CASE WHEN coalesce(pre.pay,0)>=1000 THEN '1超R' WHEN pre.pay>=200 THEN '2大R' WHEN pre.pay>=50 THEN '3中R' WHEN pre.pay>0 THEN '4小R' ELSE '5免费' END r
 FROM a LEFT JOIN pre ON a.p=pre.p AND a.user_id=pre.user_id LEFT JOIN ord ON a.p=ord.p AND a.user_id=ord.user_id
 WHERE a.bait>0)
SELECT p,IF(grouping(r)=1,'ALL',r) r,count(*) users,count_if(rev>0) buyers,sum(rev) revenue,max(rev) max_pay,
 sum(bait) bait,avg(bait) bait_avg,approx_percentile(bait,0.5) bait_p50,approx_percentile(bait,0.9) bait_p90,
 avg(days) days_avg,sum(coin_in) coin_in,avg(coin_in) coin_avg,approx_percentile(coin_in,0.5) coin_p50,
 approx_percentile(coin_in,0.9) coin_p90,sum(trade_in) trade_in,sum(exchange_out) exchange_out,
 count_if(exchange_out>0) exchangers,count_if(coin_in>=100000) coin_100k_users,count_if(rod=6) rod6,
 count_if(bait>=1320) fish_level8_users,count_if(bait>=500) bait500_users
FROM u GROUP BY GROUPING SETS ((p,r),(p)) ORDER BY 1,2
