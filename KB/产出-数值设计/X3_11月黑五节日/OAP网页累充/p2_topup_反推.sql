-- P2 周年 OAP 累充反推（TRINO_AWS, v1041；created_at/partition_date 为北京时间）。2026-10-23
-- 1) 档位编号与发奖人数
SELECT reason_sub_id, min(partition_date) d0, max(partition_date) d1, count(DISTINCT user_id) users
FROM v1041.ods_user_asset WHERE partition_date>='2026-08-20' AND change_type='1' AND reason_id='oap_topup_reward' GROUP BY 1;
-- 2) 门槛：领奖时刻活动内累计网页币（11631001 / web_charge）的最小值与 P5
WITH w AS (SELECT user_id, created_at t, CAST(change_count AS double) c FROM v1041.ods_user_asset
           WHERE partition_date BETWEEN '2026-08-24' AND '2026-09-05' AND change_type='1' AND reason_id='web_charge' AND asset_id='11631001'),
cl AS (SELECT user_id, reason_sub_id k, min(created_at) t FROM v1041.ods_user_asset
       WHERE partition_date BETWEEN '2026-08-26' AND '2026-09-05' AND change_type='1' AND reason_id='oap_topup_reward' GROUP BY 1,2),
j AS (SELECT cl.k, cl.user_id, sum(CASE WHEN w.t>=TIMESTAMP '2026-08-26 00:00:00' AND w.t<=cl.t THEN w.c ELSE 0 END) cum
      FROM cl LEFT JOIN w ON w.user_id=cl.user_id GROUP BY 1,2)
SELECT k, count(*) u, min(cum) mn, approx_percentile(cum,0.05) p05, approx_percentile(cum,0.5) p50 FROM j GROUP BY 1;
-- 3) 前/中/后 9 天网页买币（/105 ≈ 美元）
SELECT CASE WHEN partition_date<='2026-08-25' THEN 'A' WHEN partition_date<='2026-09-03' THEN 'B' ELSE 'C' END ph,
       count(DISTINCT user_id) u, round(sum(CAST(change_count AS double))/105,0) usd_est
FROM v1041.ods_user_asset WHERE partition_date BETWEEN '2026-08-17' AND '2026-09-12' AND change_type='1' AND reason_id='web_charge' AND asset_id='11631001' GROUP BY 1;
-- 4) P2 网页币每日走势（找高点）：日中位 ≈$33.8k，累充窗口没造出高点（10-23）
SELECT partition_date d, count(DISTINCT user_id) u, round(sum(CAST(change_count AS double))/105,0) usd
FROM v1041.ods_user_asset WHERE partition_date BETWEEN '2026-03-01' AND '2026-10-23' AND change_type='1' AND reason_id='web_charge' AND asset_id='11631001' GROUP BY 1 ORDER BY 1;
-- 5) OAP 活动窗口定位：reason 含 oap 的每日人数（oap_recharge=定存, oap_topup_reward=累充, oap_week_reward=网页月卡常驻）
SELECT reason_id, partition_date d, count(DISTINCT user_id) u FROM v1041.ods_user_asset
WHERE partition_date BETWEEN '2024-06-01' AND '2026-10-23' AND change_type IN ('1','2') AND lower(reason_id) LIKE '%oap%' GROUP BY 1,2;
-- 长区间 ods_user_asset 扫描会撞 worker 崩溃，按 ~10 个月一段拆开跑
