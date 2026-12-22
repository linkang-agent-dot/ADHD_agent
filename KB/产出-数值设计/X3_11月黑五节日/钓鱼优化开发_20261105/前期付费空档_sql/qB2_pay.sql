-- 稳健性队列B：2026-09-30~10-28 开的服，只取已走完的服龄日（截至 2026-11-27 08:00）
-- 服龄日付费：pay_status=1 且 actual_charge>0（剔测试单），收入 = sum(pay_price) 美元标价；服龄日定义同 q1
WITH s(server_id, t0) AS (VALUES
('2900',TIMESTAMP '2026-09-30 08:03:40'),
('2910',TIMESTAMP '2026-10-02 08:03:47'),
('2920',TIMESTAMP '2026-10-04 08:04:15'),
('2930',TIMESTAMP '2026-10-06 08:04:28'),
('2940',TIMESTAMP '2026-10-08 08:04:30'),
('2950',TIMESTAMP '2026-10-10 08:04:30'),
('2960',TIMESTAMP '2026-10-12 08:03:32'),
('2970',TIMESTAMP '2026-10-14 08:04:05'),
('2980',TIMESTAMP '2026-10-16 08:03:45'),
('2990',TIMESTAMP '2026-10-18 08:03:32'),
('3000',TIMESTAMP '2026-10-20 08:03:27'),
('3010',TIMESTAMP '2026-10-22 08:04:00'),
('3020',TIMESTAMP '2026-10-24 08:03:53'),
('3030',TIMESTAMP '2026-10-26 08:03:32'),
('3040',TIMESTAMP '2026-10-28 08:03:44'))
SELECT o.server_id, CAST(floor(date_diff('second', s.t0, o.created_at)/86400.0) AS integer)+1 AS age,
       count(DISTINCT o.user_id) AS payers, round(sum(o.pay_price),2) AS rev, count(*) AS orders,
       round(max(o.pay_price),2) AS max_order
FROM v1090.ods_user_order o JOIN s ON s.server_id=o.server_id
WHERE o.partition_date BETWEEN '2026-09-30' AND '2026-11-27'
  AND o.pay_status=1 AND o.actual_charge>0
  AND o.created_at >= s.t0 AND o.created_at < s.t0 + INTERVAL '60' DAY AND o.created_at < TIMESTAMP '2026-11-27 08:00:00'
GROUP BY 1,2
