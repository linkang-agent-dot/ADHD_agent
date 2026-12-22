WITH old_cohorts(activity, cfg_id, server_id, start_ts) AS (
    VALUES
        ('航海之路', '102804', '2520', TIMESTAMP '2026-08-01 08:00:00'),
        ('航海之路', '102804', '2530', TIMESTAMP '2026-08-01 08:00:00'),
        ('航海之路', '102804', '2540', TIMESTAMP '2026-08-03 08:00:00'),
        ('航海之路', '102804', '2550', TIMESTAMP '2026-08-03 08:00:00'),
        ('航海之路', '102804', '2560', TIMESTAMP '2026-08-05 08:00:00'),
        ('航海之路', '102804', '2570', TIMESTAMP '2026-08-05 08:00:00'),
        ('航海之路', '102804', '2580', TIMESTAMP '2026-08-07 08:00:00'),
        ('航海之路', '102804', '2590', TIMESTAMP '2026-08-07 08:00:00'),
        ('航海之路', '102804', '2600', TIMESTAMP '2026-08-09 08:00:00'),
        ('航海之路', '102804', '2610', TIMESTAMP '2026-08-09 08:00:00'),
        ('航海之路', '102804', '2620', TIMESTAMP '2026-08-11 08:00:00'),
        ('航海之路', '102804', '2630', TIMESTAMP '2026-08-11 08:00:00'),
        ('航海之路', '102804', '2640', TIMESTAMP '2026-08-13 08:00:00'),
        ('航海之路', '102804', '2650', TIMESTAMP '2026-08-13 08:00:00'),
        ('航海之路', '102804', '2660', TIMESTAMP '2026-08-15 08:00:00'),
        ('航海之路', '102804', '2670', TIMESTAMP '2026-08-15 08:00:00'),
        ('尼罗航海', '101023', '2440', TIMESTAMP '2026-08-01 08:00:00'),
        ('尼罗航海', '101023', '2450', TIMESTAMP '2026-08-01 08:00:00'),
        ('尼罗航海', '101023', '2460', TIMESTAMP '2026-08-03 08:00:00'),
        ('尼罗航海', '101023', '2470', TIMESTAMP '2026-08-03 08:00:00'),
        ('尼罗航海', '101023', '2480', TIMESTAMP '2026-08-05 08:00:00'),
        ('尼罗航海', '101023', '2490', TIMESTAMP '2026-08-05 08:00:00')
),
participants AS (
    SELECT c.activity, c.server_id, COUNT(DISTINCT a.user_id) AS participants
    FROM old_cohorts c
    JOIN iceberg.v1090.ods_user_activity a
      ON a.server_id = c.server_id
     AND a.activity_start_time = c.start_ts
     AND a.activity_type = '0'
     AND json_extract_scalar(a.attribute1, '$.activityCfgID') = c.cfg_id
     AND a.created_at >= c.start_ts
     AND a.created_at < c.start_ts + INTERVAL '3' DAY
     AND a.partition_date BETWEEN '2026-08-01' AND '2026-08-17'
    GROUP BY 1,2
),
all_game_payers AS (
    SELECT c.activity, c.server_id, COUNT(DISTINCT o.user_id) AS all_game_payers
    FROM old_cohorts c
    JOIN iceberg.v1090.dl_user_order o
      ON o.server_id = c.server_id
     AND o.pay_time >= c.start_ts
     AND o.pay_time < c.start_ts + INTERVAL '3' DAY
     AND o.partition_date BETWEEN '2026-08-01' AND '2026-08-17'
     AND o.pay_price > 0
    GROUP BY 1,2
),
activity_pay AS (
    SELECT c.activity, c.server_id,
           SUM(o.pay_price) AS activity_revenue,
           COUNT(DISTINCT o.user_id) AS activity_payers
    FROM old_cohorts c
    JOIN iceberg.v1090.dl_user_order o
      ON o.server_id = c.server_id
     AND o.pay_time >= c.start_ts
     AND o.pay_time < c.start_ts + INTERVAL '3' DAY
     AND o.partition_date BETWEEN '2026-08-01' AND '2026-08-17'
     AND (
         (c.activity = '航海之路' AND (
             o.iap_id IN ('207102','207104','207106','207108','207110','207112','280003','280006','280007')
             OR TRY_CAST(o.iap_id AS integer) BETWEEN 2804001 AND 2804011
         ))
         OR
         (c.activity = '尼罗航海' AND (
             TRY_CAST(o.iap_id AS integer) BETWEEN 210601 AND 210632
             OR o.iap_id IN ('130020','130021','1002001','207102','207104','207106','207108','207110','207112','280002','280004','280005')
             OR TRY_CAST(o.iap_id AS integer) BETWEEN 2808012 AND 2808022
         ))
     )
    GROUP BY 1,2
),
per_server AS (
    SELECT c.activity, c.server_id,
           COALESCE(ap.activity_revenue, DECIMAL '0') AS activity_revenue,
           COALESCE(ap.activity_payers, 0) AS activity_payers,
           p.participants,
           COALESCE(g.all_game_payers, 0) AS all_game_payers,
           100.0 * COALESCE(ap.activity_payers, 0) / NULLIF(p.participants, 0) AS pay_rate_pct,
           COALESCE(ap.activity_revenue, DECIMAL '0') / NULLIF(g.all_game_payers, 0) AS paid_player_arpu,
           COALESCE(ap.activity_revenue, DECIMAL '0') / NULLIF(ap.activity_payers, 0) AS arppu
    FROM old_cohorts c
    LEFT JOIN participants p
      ON p.activity = c.activity AND p.server_id = c.server_id
    LEFT JOIN all_game_payers g
      ON g.activity = c.activity AND g.server_id = c.server_id
    LEFT JOIN activity_pay ap
      ON ap.activity = c.activity AND ap.server_id = c.server_id
)
SELECT activity,
       COUNT(*) AS old_server_count,
       ROUND(AVG(CAST(activity_revenue AS double)), 2) AS avg_revenue_per_server,
       ROUND(AVG(pay_rate_pct), 2) AS avg_pay_rate_pct,
       ROUND(AVG(CAST(paid_player_arpu AS double)), 2) AS avg_paid_player_arpu,
       ROUND(AVG(CAST(arppu AS double)), 2) AS avg_arppu,
       ROUND(approx_percentile(pay_rate_pct, 0.5), 2) AS median_pay_rate_pct,
       ROUND(approx_percentile(CAST(paid_player_arpu AS double), 0.5), 2) AS median_paid_player_arpu,
       ROUND(approx_percentile(CAST(arppu AS double), 0.5), 2) AS median_arppu
FROM per_server
GROUP BY 1
ORDER BY 1
