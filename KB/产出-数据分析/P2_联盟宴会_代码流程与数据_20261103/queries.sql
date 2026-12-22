-- P2 联盟宴会 数仓口径（TRINO_AWS, v1041）2026-11-03
-- 1) 参与：按服/日/行为
SELECT partition_date d, server_id, reason_id, count(*) n, count(distinct user_id) u, sum(change_count) cnt
FROM v1041.ods_user_asset
WHERE partition_date BETWEEN '2025-04-10' AND '2025-05-31' AND reason_id LIKE 'union_feast%'
GROUP BY 1,2,3 ORDER BY 1,2,3;
-- reason_id: union_feast_cook / _donate / _send_gift / _get_gift / _rcv_privilege_daily / _join_desk / _table_palce_person
-- (2025-06-01 之后到 2026-11 全部为空)

-- 2) 付费：礼包号段 2013500340~352
SELECT split_part(iap_id,'_',1) t, min(pay_price) p, count(*) n, count(distinct user_id) u, sum(pay_price) rev
FROM v1041.ods_user_order
WHERE pay_status=1 AND partition_date >= '2025-03-01'
  AND split_part(iap_id,'_',1) BETWEEN '2013500340' AND '2013500352'
GROUP BY 1 ORDER BY 1;

-- 3) 同服同窗口大盘
WITH w AS (SELECT * FROM (VALUES ('2083202','2025-04-15','2025-04-22'),('2083302','2025-04-17','2025-04-24'),
  ('2083402','2025-04-20','2025-04-27'),('2083502','2025-04-22','2025-04-30')) t(sid,a,b))
SELECT w.sid, count(distinct o.user_id) payers, sum(o.pay_price) rev,
  sum(CASE WHEN split_part(o.iap_id,'_',1) BETWEEN '2013500340' AND '2013500352' THEN o.pay_price END) feast_rev
FROM v1041.ods_user_order o JOIN w ON o.server_id=w.sid AND o.partition_date BETWEEN w.a AND w.b
WHERE o.pay_status=1 AND o.partition_date BETWEEN '2025-04-15' AND '2025-04-30'
GROUP BY 1 ORDER BY 1;
