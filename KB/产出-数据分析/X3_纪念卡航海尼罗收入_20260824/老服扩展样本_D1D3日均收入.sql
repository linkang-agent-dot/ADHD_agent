WITH raw_instances AS (
    SELECT
        CASE
            WHEN json_extract_scalar(attribute1, '$.activityCfgID') = '102804' THEN 'voyage'
            ELSE 'nile'
        END AS activity_key,
        server_id,
        activity_start_time AS start_ts,
        MAX(activity_end_time) AS end_ts
    FROM iceberg.v1090.ods_user_activity
    WHERE partition_date BETWEEN '2026-07-01' AND '2026-08-21'
      AND activity_type = '0'
      AND json_extract_scalar(attribute1, '$.activityCfgID') IN ('102804','101023')
      AND activity_start_time >= TIMESTAMP '2026-07-01 00:00:00'
    GROUP BY 1,2,3
),
old_instances AS (
    SELECT activity_key, server_id, start_ts, end_ts
    FROM (
        SELECT *, ROW_NUMBER() OVER (PARTITION BY activity_key, server_id ORDER BY start_ts) AS rn
        FROM raw_instances
        WHERE (activity_key = 'voyage' AND end_ts < TIMESTAMP '2026-08-20 20:29:25')
           OR (activity_key = 'nile' AND end_ts < TIMESTAMP '2026-08-21 00:22:50')
    )
    WHERE rn = 1
),
days(lifecycle_day) AS (VALUES 1,2,3),
pay_by_server_day AS (
    SELECT i.activity_key, i.server_id,
           CAST(floor(date_diff('second', i.start_ts, o.pay_time) / 86400.0) AS integer) + 1 AS lifecycle_day,
           SUM(o.pay_price) AS revenue_usd,
           COUNT(DISTINCT o.user_id) AS payers
    FROM old_instances i
    JOIN iceberg.v1090.dl_user_order o
      ON o.server_id = i.server_id
     AND o.pay_time >= i.start_ts
     AND o.pay_time < i.start_ts + INTERVAL '3' DAY
     AND o.pay_price > 0
    WHERE o.partition_date BETWEEN '2026-07-01' AND '2026-08-18'
      AND (
          (i.activity_key = 'voyage' AND (
              o.iap_id IN ('207102','207104','207106','207108','207110','207112',
                           '280003','280006','280007')
              OR TRY_CAST(o.iap_id AS integer) BETWEEN 2804001 AND 2804011
          ))
          OR
          (i.activity_key = 'nile' AND (
              TRY_CAST(o.iap_id AS integer) BETWEEN 210601 AND 210632
              OR o.iap_id IN ('130020','130021','1002001',
                              '207102','207104','207106','207108','207110','207112',
                              '280002','280004','280005')
              OR TRY_CAST(o.iap_id AS integer) BETWEEN 2808012 AND 2808022
          ))
      )
    GROUP BY 1,2,3
),
filled AS (
    SELECT i.activity_key, i.server_id, d.lifecycle_day,
           COALESCE(p.revenue_usd, DECIMAL '0') AS revenue_usd,
           COALESCE(p.payers, 0) AS payers
    FROM old_instances i
    CROSS JOIN days d
    LEFT JOIN pay_by_server_day p
      ON p.activity_key = i.activity_key
     AND p.server_id = i.server_id
     AND p.lifecycle_day = d.lifecycle_day
),
per_server AS (
    SELECT activity_key, server_id,
           SUM(revenue_usd) AS d1_d3_revenue,
           SUM(payers) AS payer_day_sum,
           MAX(CASE WHEN lifecycle_day = 1 THEN revenue_usd ELSE DECIMAL '0' END) AS d1_revenue,
           MAX(CASE WHEN lifecycle_day = 2 THEN revenue_usd ELSE DECIMAL '0' END) AS d2_revenue,
           MAX(CASE WHEN lifecycle_day = 3 THEN revenue_usd ELSE DECIMAL '0' END) AS d3_revenue
    FROM filled
    GROUP BY 1,2
)
SELECT activity_key,
       COUNT(*) AS old_server_count,
       ROUND(AVG(CAST(d1_revenue AS double)), 2) AS avg_d1_revenue_per_server,
       ROUND(AVG(CAST(d2_revenue AS double)), 2) AS avg_d2_revenue_per_server,
       ROUND(AVG(CAST(d3_revenue AS double)), 2) AS avg_d3_revenue_per_server,
       ROUND(AVG(CAST(d1_d3_revenue AS double)), 2) AS avg_d1_d3_revenue_per_server,
       ROUND(AVG(CAST(d1_d3_revenue AS double)) / 3.0, 2) AS avg_daily_revenue_per_server,
       ROUND(approx_percentile(CAST(d1_d3_revenue AS double), 0.5), 2) AS median_d1_d3_revenue_per_server
FROM per_server
GROUP BY 1
ORDER BY 1;
