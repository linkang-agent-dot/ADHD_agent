-- 新补的按期末最高竿分组产币；不重新计算已有收入。
WITH w AS (SELECT * FROM (VALUES ('春节','2026-01-20','2026-01-27'),('深海','2026-06-24','2026-07-01')) t(p,s,e)),
a AS (SELECT w.p,a.user_id,
 sum(IF(a.asset_id='11112833' AND a.change_type='2' AND a.reason_id='fishing_drop',try_cast(a.change_count AS bigint),0)) bait,
 sum(IF(a.asset_id='11112840' AND a.change_type='1' AND a.reason_id='fishing_trade',try_cast(a.change_count AS bigint),0)) trade_coin,
 sum(IF(a.asset_id IN ('11116304','11111105','11111156') AND a.change_type='1' AND a.reason_id='activity_exchange' AND a.reason_sub_id='21127700',
     try_cast(a.change_count AS bigint)*IF(a.asset_id='11116304',5000,800),0)) common_material_x3_equivalent_gems
 FROM v1041.ods_user_asset a JOIN w ON a.partition_date BETWEEN w.s AND w.e
 WHERE (a.partition_date BETWEEN '2026-01-20' AND '2026-01-27' OR a.partition_date BETWEEN '2026-06-24' AND '2026-07-01')
 AND a.asset_id IN ('11112833','11112840','11116304','11111105','11111156') GROUP BY 1,2),
r AS (SELECT w.p,o.user_id,max(cast(split_part(o.iap_id,'_',1) AS bigint)-2013450059) rod
 FROM v1041.ods_user_order o JOIN w ON o.partition_date BETWEEN w.s AND w.e
 WHERE o.pay_status=1 AND split_part(o.iap_id,'_',1) IN ('2013450061','2013450062','2013450063','2013450064','2013450065')
 AND (o.partition_date BETWEEN '2026-01-20' AND '2026-01-27' OR o.partition_date BETWEEN '2026-06-24' AND '2026-07-01') GROUP BY 1,2)
SELECT a.p,coalesce(r.rod,1) rod,count(*) users,sum(a.bait) bait,sum(a.trade_coin) trade_coin,
 sum(a.common_material_x3_equivalent_gems) common_material_x3_equivalent_gems
FROM a LEFT JOIN r ON r.p=a.p AND r.user_id=a.user_id WHERE a.bait>0 GROUP BY 1,2 ORDER BY 1,2
