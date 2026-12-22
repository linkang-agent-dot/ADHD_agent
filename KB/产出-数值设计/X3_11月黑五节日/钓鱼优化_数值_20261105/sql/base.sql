-- 分母为观察到钓鱼行为的部署服，在同一8天窗内的全部游戏买家；另给共同服段。
WITH w AS (SELECT * FROM (VALUES
 ('春节','2026-01-20','2026-01-27'),('深海','2026-06-24','2026-07-01')) t(p,s,e)),
sv AS (SELECT DISTINCT w.p,a.server_id FROM v1041.ods_user_asset a
 JOIN w ON a.partition_date BETWEEN w.s AND w.e
 WHERE (a.partition_date BETWEEN '2026-01-20' AND '2026-01-27' OR a.partition_date BETWEEN '2026-06-24' AND '2026-07-01')
 AND a.asset_id='11112833' AND a.change_type='2' AND a.reason_id='fishing_drop'),
common AS (SELECT server_id FROM sv GROUP BY 1 HAVING count(DISTINCT p)=2),
o AS (SELECT w.p,o.user_id,o.server_id,o.pay_price,
 CASE WHEN split_part(o.iap_id,'_',1) IN
 ('2013450053','2013450054','2013450055','2013450056','2013450057','2013450058','2013450059','2013450060') THEN '等级礼包'
 WHEN split_part(o.iap_id,'_',1) IN ('2013450061','2013450062','2013450063','2013450064','2013450065') THEN '鱼竿'
 WHEN split_part(o.iap_id,'_',1) IN ('2013450066','2013450067','2013450068','2013450069','2013450070','2013450071') THEN '鱼饵补给'
 WHEN split_part(o.iap_id,'_',1) IN ('2013450072','2013450073','2013450074') THEN '随机礼包'
 WHEN split_part(o.iap_id,'_',1)='2013450075' THEN 'BP' ELSE '其他' END family
 FROM v1041.ods_user_order o JOIN w ON o.partition_date BETWEEN w.s AND w.e
 JOIN sv ON sv.p=w.p AND sv.server_id=o.server_id
 WHERE o.pay_status=1 AND (o.partition_date BETWEEN '2026-01-20' AND '2026-01-27' OR o.partition_date BETWEEN '2026-06-24' AND '2026-07-01')),
x AS (SELECT o.*, '全观察部署服' scope FROM o UNION ALL SELECT o.*, '共同部署服' scope FROM o JOIN common c ON o.server_id=c.server_id)
SELECT p,scope,IF(grouping(family)=1,'ALL',family) family,
 count(DISTINCT server_id) servers,count(DISTINCT user_id) buyers,sum(pay_price) revenue,count(*) orders,
 count(DISTINCT IF(family<>'其他',user_id)) fishing_buyers,sum(IF(family<>'其他',pay_price,0)) fishing_revenue
FROM x GROUP BY GROUPING SETS ((p,scope,family),(p,scope)) ORDER BY 1,2,3
