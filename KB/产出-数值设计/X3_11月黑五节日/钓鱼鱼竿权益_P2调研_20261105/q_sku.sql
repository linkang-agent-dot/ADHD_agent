-- P2 钓鱼每期每个 SKU × R 级：订单/买家/收入；R 级 = 窗口开始前 30 天全游戏付费（超R≥$1000/大R $200-999/中R $50-199/小R $1-49/免费 0）
-- 窗口（北京时间，created_at/partition_date 已是北京时间）：春节 2026-01-20~01-27，深海 2026-06-24~07-01
WITH w AS (SELECT * FROM (VALUES ('春节','2026-01-20','2026-01-27','2025-12-21'),('深海','2026-06-24','2026-07-01','2026-05-25')) t(p,s,e,b)),
part AS (SELECT w.p, a.user_id, max(a.server_id) sid, sum(TRY_CAST(a.change_count AS bigint)) bait
  FROM v1041.ods_user_asset a JOIN w ON a.partition_date BETWEEN w.s AND w.e
  WHERE a.asset_id='11112833' AND a.change_type='2' AND a.reason_id='fishing_drop'
    AND (a.partition_date BETWEEN '2026-01-20' AND '2026-01-27' OR a.partition_date BETWEEN '2026-06-24' AND '2026-07-01')
  GROUP BY 1,2),
pre AS (SELECT w.p, o.user_id, sum(o.pay_price) pay FROM v1041.ods_user_order o JOIN w ON o.partition_date >= w.b AND o.partition_date < w.s
  WHERE o.pay_status=1 AND (o.partition_date BETWEEN '2025-12-21' AND '2026-01-19' OR o.partition_date BETWEEN '2026-05-25' AND '2026-06-23') GROUP BY 1,2),
ord AS (SELECT w.p, o.user_id, split_part(o.iap_id,'_',1) tpl, count(*) n, sum(o.pay_price) rev FROM v1041.ods_user_order o JOIN w ON o.partition_date BETWEEN w.s AND w.e
  WHERE o.pay_status=1 AND split_part(o.iap_id,'_',1) BETWEEN '2013450053' AND '2013450075'
    AND (o.partition_date BETWEEN '2026-01-20' AND '2026-01-27' OR o.partition_date BETWEEN '2026-06-24' AND '2026-07-01') GROUP BY 1,2,3),
u AS (SELECT coalesce(pt.p, x.p) p, coalesce(pt.user_id, x.user_id) user_id FROM part pt FULL JOIN (SELECT DISTINCT p, user_id FROM ord) x ON pt.p=x.p AND pt.user_id=x.user_id),
lv AS (SELECT u.p, u.user_id, CASE WHEN coalesce(pre.pay,0)>=1000 THEN '1超R' WHEN pre.pay>=200 THEN '2大R' WHEN pre.pay>=50 THEN '3中R' WHEN pre.pay>0 THEN '4小R' ELSE '5免费' END r,
  IF(pt.user_id IS NULL,0,1) isp FROM u LEFT JOIN pre ON pre.p=u.p AND pre.user_id=u.user_id LEFT JOIN part pt ON pt.p=u.p AND pt.user_id=u.user_id)
SELECT lv.p, IF(grouping(lv.r)=1,'ALL',lv.r) r, IF(grouping(ord.tpl)=1,'ALL',coalesce(ord.tpl,'none')) tpl, count(DISTINCT lv.user_id) users, count(DISTINCT IF(ord.tpl IS NOT NULL, lv.user_id)) buyers, sum(coalesce(ord.n,0)) n, sum(coalesce(ord.rev,0)) rev, count(DISTINCT IF(lv.isp=1, lv.user_id)) part, count(DISTINCT IF(ord.n>=2, lv.user_id)) rep
FROM lv LEFT JOIN ord ON ord.p=lv.p AND ord.user_id=lv.user_id
GROUP BY GROUPING SETS ((lv.p, lv.r, ord.tpl), (lv.p, ord.tpl), (lv.p, lv.r), (lv.p))
ORDER BY 1,2,3
