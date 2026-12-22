-- 服龄日 玩家等级分布：ods_user_daily.snapshot_value basic.level，按 服×玩家×服龄日 取最大等级；分母=当日有快照的玩家（≈DAU，抽查 3 服与 ods_user_login 差 3~6%）
WITH s(server_id, t0) AS (VALUES
('2600',TIMESTAMP '2026-07-28 08:04:17'),
('2610',TIMESTAMP '2026-07-28 08:09:55'),
('2620',TIMESTAMP '2026-07-30 08:04:58'),
('2630',TIMESTAMP '2026-07-30 08:10:22'),
('2640',TIMESTAMP '2026-08-01 08:04:03'),
('2650',TIMESTAMP '2026-08-01 08:09:46'),
('2660',TIMESTAMP '2026-08-03 08:04:04'),
('2670',TIMESTAMP '2026-08-03 08:09:40'),
('2680',TIMESTAMP '2026-08-05 08:03:59'),
('2690',TIMESTAMP '2026-08-07 08:03:38'),
('2700',TIMESTAMP '2026-08-09 08:03:47'),
('2710',TIMESTAMP '2026-08-11 08:04:06'),
('2720',TIMESTAMP '2026-08-13 08:04:24'),
('2730',TIMESTAMP '2026-08-15 08:05:53'),
('2740',TIMESTAMP '2026-08-17 10:52:20'),
('2750',TIMESTAMP '2026-08-19 08:03:41'),
('2760',TIMESTAMP '2026-08-21 08:04:04'),
('2770',TIMESTAMP '2026-08-23 08:03:41'),
('2780',TIMESTAMP '2026-08-26 08:05:27'),
('2790',TIMESTAMP '2026-08-29 08:03:57'),
('2800',TIMESTAMP '2026-09-01 08:04:08'),
('2810',TIMESTAMP '2026-09-04 08:03:44'),
('2820',TIMESTAMP '2026-09-07 08:04:26'),
('2830',TIMESTAMP '2026-09-10 08:03:38'),
('2840',TIMESTAMP '2026-09-13 08:03:43'),
('2850',TIMESTAMP '2026-09-16 08:04:01'),
('2860',TIMESTAMP '2026-09-19 14:10:08'),
('2870',TIMESTAMP '2026-09-22 08:04:11'),
('2880',TIMESTAMP '2026-09-25 08:03:48'),
('2890',TIMESTAMP '2026-09-28 08:03:40')),
u AS (SELECT d.server_id, d.user_id, CAST(floor(date_diff('second', s.t0, d.created_at)/86400.0) AS integer)+1 AS age,
        max(try_cast(json_extract_scalar(d.snapshot_value,'$.basic.level') AS integer)) lv
      FROM v1090.ods_user_daily d JOIN s ON s.server_id=d.server_id
      WHERE d.partition_date BETWEEN '2026-07-28' AND '2026-11-28' AND d.created_at >= s.t0 AND d.created_at < s.t0 + INTERVAL '60' DAY
      GROUP BY 1,2,3)
SELECT age, count(*) n, count_if(lv IS NULL) n_null, count_if(lv>=3) ge3, count_if(lv>=5) ge5, count_if(lv>=7) ge7, count_if(lv>=8) ge8, count_if(lv>=10) ge10, count_if(lv>=14) ge14,
       approx_percentile(lv,0.25) p25, approx_percentile(lv,0.5) p50, approx_percentile(lv,0.75) p75
FROM u GROUP BY 1 ORDER BY 1
