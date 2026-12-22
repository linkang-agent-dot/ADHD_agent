WITH cohorts(activity, version_cohort, cfg_id, card_id, asset_id, server_id, start_ts, pre_date) AS (
    VALUES
        ('航海之路', '老服无新卡', '102804', '41', 'Item_180041', '2520', TIMESTAMP '2026-08-01 08:00:00', '2026-07-31'),
        ('航海之路', '老服无新卡', '102804', '41', 'Item_180041', '2530', TIMESTAMP '2026-08-01 08:00:00', '2026-07-31'),
        ('航海之路', '老服无新卡', '102804', '41', 'Item_180041', '2540', TIMESTAMP '2026-08-03 08:00:00', '2026-08-02'),
        ('航海之路', '老服无新卡', '102804', '41', 'Item_180041', '2550', TIMESTAMP '2026-08-03 08:00:00', '2026-08-02'),
        ('航海之路', '老服无新卡', '102804', '41', 'Item_180041', '2560', TIMESTAMP '2026-08-05 08:00:00', '2026-08-04'),
        ('航海之路', '老服无新卡', '102804', '41', 'Item_180041', '2570', TIMESTAMP '2026-08-05 08:00:00', '2026-08-04'),
        ('航海之路', '老服无新卡', '102804', '41', 'Item_180041', '2580', TIMESTAMP '2026-08-07 08:00:00', '2026-08-06'),
        ('航海之路', '老服无新卡', '102804', '41', 'Item_180041', '2590', TIMESTAMP '2026-08-07 08:00:00', '2026-08-06'),
        ('航海之路', '老服无新卡', '102804', '41', 'Item_180041', '2600', TIMESTAMP '2026-08-09 08:00:00', '2026-08-08'),
        ('航海之路', '老服无新卡', '102804', '41', 'Item_180041', '2610', TIMESTAMP '2026-08-09 08:00:00', '2026-08-08'),
        ('航海之路', '老服无新卡', '102804', '41', 'Item_180041', '2620', TIMESTAMP '2026-08-11 08:00:00', '2026-08-10'),
        ('航海之路', '老服无新卡', '102804', '41', 'Item_180041', '2630', TIMESTAMP '2026-08-11 08:00:00', '2026-08-10'),
        ('航海之路', '老服无新卡', '102804', '41', 'Item_180041', '2640', TIMESTAMP '2026-08-13 08:00:00', '2026-08-12'),
        ('航海之路', '老服无新卡', '102804', '41', 'Item_180041', '2650', TIMESTAMP '2026-08-13 08:00:00', '2026-08-12'),
        ('航海之路', '老服无新卡', '102804', '41', 'Item_180041', '2660', TIMESTAMP '2026-08-15 08:00:00', '2026-08-14'),
        ('航海之路', '老服无新卡', '102804', '41', 'Item_180041', '2670', TIMESTAMP '2026-08-15 08:00:00', '2026-08-14'),
        ('航海之路', '新服有新卡', '102804', '89', 'Item_180089', '2700', TIMESTAMP '2026-08-21 08:00:00', '2026-08-20'),
        ('尼罗航海', '老服无新卡', '101023', '76', 'Item_180076', '2440', TIMESTAMP '2026-08-01 08:00:00', '2026-07-31'),
        ('尼罗航海', '老服无新卡', '101023', '76', 'Item_180076', '2450', TIMESTAMP '2026-08-01 08:00:00', '2026-07-31'),
        ('尼罗航海', '老服无新卡', '101023', '76', 'Item_180076', '2460', TIMESTAMP '2026-08-03 08:00:00', '2026-08-02'),
        ('尼罗航海', '老服无新卡', '101023', '76', 'Item_180076', '2470', TIMESTAMP '2026-08-03 08:00:00', '2026-08-02'),
        ('尼罗航海', '老服无新卡', '101023', '76', 'Item_180076', '2480', TIMESTAMP '2026-08-05 08:00:00', '2026-08-04'),
        ('尼罗航海', '老服无新卡', '101023', '76', 'Item_180076', '2490', TIMESTAMP '2026-08-05 08:00:00', '2026-08-04'),
        ('尼罗航海', '新服有新卡', '101023', '88', 'Item_180088', '2660', TIMESTAMP '2026-08-21 08:00:00', '2026-08-20'),
        ('尼罗航海', '新服有新卡', '101023', '88', 'Item_180088', '2670', TIMESTAMP '2026-08-21 08:00:00', '2026-08-20')
),
r_snapshot AS (
    SELECT DISTINCT c.pre_date, r.user_id
    FROM (SELECT DISTINCT pre_date FROM cohorts) c
    JOIN iceberg.v1090.dl_user_rlevel_all_info r
      ON r.partition_date = c.pre_date
     AND r.game_cd = 1090
     AND r.rlevel = 'chaoR'
),
participants AS (
    SELECT DISTINCT c.activity, c.version_cohort, c.card_id, c.asset_id,
           c.server_id, c.start_ts, c.pre_date, a.user_id
    FROM cohorts c
    JOIN iceberg.v1090.ods_user_activity a
      ON a.server_id = c.server_id
     AND a.activity_start_time = c.start_ts
     AND json_extract_scalar(a.attribute1, '$.activityCfgID') = c.cfg_id
     AND a.activity_type = '0'
     AND a.created_at >= c.start_ts
     AND a.created_at < c.start_ts + INTERVAL '3' DAY
     AND a.partition_date BETWEEN '2026-08-01' AND '2026-08-23'
),
super_participants AS (
    SELECT p.*
    FROM participants p
    JOIN r_snapshot r ON r.pre_date = p.pre_date AND r.user_id = p.user_id
),
asset_by_user_day AS (
    SELECT c.activity, c.version_cohort, c.card_id, c.server_id, c.start_ts,
           a.user_id,
           CAST(floor(date_diff('second', c.start_ts, a.created_at) / 86400.0) AS integer) + 1 AS lifecycle_day,
           SUM(a.change_count) AS copies
    FROM cohorts c
    JOIN iceberg.v1090.ods_user_asset a
      ON a.server_id = c.server_id
     AND a.asset_id = c.asset_id
     AND a.change_type = '1'
     AND a.created_at >= c.start_ts
     AND a.created_at < c.start_ts + INTERVAL '3' DAY
     AND a.partition_date BETWEEN '2026-08-01' AND '2026-08-23'
    GROUP BY 1,2,3,4,5,6,7
),
super_asset_day AS (
    SELECT a.*
    FROM asset_by_user_day a
    JOIN super_participants p
      ON p.activity = a.activity
     AND p.version_cohort = a.version_cohort
     AND p.card_id = a.card_id
     AND p.server_id = a.server_id
     AND p.start_ts = a.start_ts
     AND p.user_id = a.user_id
),
super_asset_cum AS (
    SELECT activity, version_cohort, card_id, user_id, SUM(copies) AS copies
    FROM super_asset_day
    GROUP BY 1,2,3,4
),
super_counts AS (
    SELECT activity, version_cohort, card_id, COUNT(DISTINCT user_id) AS super_r_participants
    FROM super_participants
    GROUP BY 1,2,3
)
SELECT s.activity, s.version_cohort, s.card_id, 'D3累计' AS lifecycle_day,
       c.super_r_participants,
       COUNT(DISTINCT s.user_id) AS super_r_owners,
       ROUND(100.0 * COUNT(DISTINCT s.user_id) / NULLIF(c.super_r_participants, 0), 2) AS super_r_acquisition_rate_pct,
       SUM(s.copies) AS acquired_copies,
       ROUND(AVG(CAST(s.copies AS double)), 2) AS avg_copies_per_owner,
       approx_percentile(s.copies, 0.5) AS median_copies,
       approx_percentile(s.copies, 0.9) AS p90_copies,
       MAX(s.copies) AS max_copies,
       ROUND(100.0 * count_if(s.copies >= 2) / NULLIF(COUNT(*), 0), 2) AS pct_owner_ge_2,
       ROUND(100.0 * count_if(s.copies >= 4) / NULLIF(COUNT(*), 0), 2) AS pct_owner_ge_4
FROM super_asset_cum s
JOIN super_counts c
  ON c.activity = s.activity
 AND c.version_cohort = s.version_cohort
 AND c.card_id = s.card_id
GROUP BY 1,2,3,4,c.super_r_participants
ORDER BY s.activity, s.version_cohort
