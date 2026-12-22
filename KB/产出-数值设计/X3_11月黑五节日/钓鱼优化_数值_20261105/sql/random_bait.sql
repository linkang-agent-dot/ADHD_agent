WITH w AS (SELECT * FROM (VALUES
 ('春节','2026-01-20','2026-01-27'),('深海','2026-06-24','2026-07-01')) t(p,s,e))
SELECT w.p,split_part(a.reason_sub_id,'_',1) tpl,try_cast(a.change_count AS bigint) qty_per_event,
 count(*) events,sum(try_cast(a.change_count AS bigint)) qty
FROM v1041.ods_user_asset a JOIN w ON a.partition_date BETWEEN w.s AND w.e
WHERE (a.partition_date BETWEEN '2026-01-20' AND '2026-01-27' OR a.partition_date BETWEEN '2026-06-24' AND '2026-07-01')
 AND a.asset_id='11112833' AND a.change_type='1' AND a.reason_id IN ('iap_pack','inner_iap_pack')
 AND split_part(a.reason_sub_id,'_',1) IN ('2013450072','2013450073','2013450074')
GROUP BY 1,2,3 ORDER BY 1,2,3
