WITH cohorts(version_key, server_id, start_ts) AS (
    VALUES
        ('old', '2440', TIMESTAMP '2026-08-01 08:00:00'),
        ('old', '2450', TIMESTAMP '2026-08-01 08:00:00'),
        ('old', '2460', TIMESTAMP '2026-08-03 08:00:00'),
        ('old', '2470', TIMESTAMP '2026-08-03 08:00:00'),
        ('old', '2480', TIMESTAMP '2026-08-05 08:00:00'),
        ('old', '2490', TIMESTAMP '2026-08-05 08:00:00'),
        ('new', '2660', TIMESTAMP '2026-08-21 08:00:00'),
        ('new', '2670', TIMESTAMP '2026-08-21 08:00:00')
),
days(lifecycle_day) AS (VALUES 1,2,3),
parts(module_part) AS (VALUES ('core'), ('child')),
pay AS (
    SELECT c.version_key, c.server_id,
           CAST(floor(date_diff('second', c.start_ts, o.pay_time) / 86400.0) AS integer) + 1 AS lifecycle_day,
           CASE
               WHEN TRY_CAST(o.iap_id AS integer) BETWEEN 210601 AND 210632
                 OR o.iap_id IN ('130020','130021','1002001') THEN 'core'
               ELSE 'child'
           END AS module_part,
           SUM(o.pay_price) AS revenue_usd,
           COUNT(DISTINCT o.user_id) AS payers
    FROM cohorts c
    JOIN iceberg.v1090.dl_user_order o
      ON o.server_id = c.server_id
     AND o.pay_time >= c.start_ts
     AND o.pay_time < c.start_ts + INTERVAL '3' DAY
     AND o.pay_price > 0
    WHERE o.partition_date BETWEEN '2026-08-01' AND '2026-08-24'
      AND (
          TRY_CAST(o.iap_id AS integer) BETWEEN 210601 AND 210632
          OR o.iap_id IN ('130020','130021','1002001',
                          '207102','207104','207106','207108','207110','207112',
                          '280002','280004','280005')
          OR TRY_CAST(o.iap_id AS integer) BETWEEN 2808012 AND 2808022
      )
    GROUP BY 1,2,3,4
),
grid AS (
    SELECT c.version_key, c.server_id, d.lifecycle_day, p.module_part
    FROM cohorts c CROSS JOIN days d CROSS JOIN parts p
),
filled AS (
    SELECT g.version_key, g.server_id, g.lifecycle_day, g.module_part,
           COALESCE(p.revenue_usd, DECIMAL '0') AS revenue_usd,
           COALESCE(p.payers, 0) AS payers
    FROM grid g
    LEFT JOIN pay p
      ON p.version_key = g.version_key
     AND p.server_id = g.server_id
     AND p.lifecycle_day = g.lifecycle_day
     AND p.module_part = g.module_part
)
SELECT version_key, lifecycle_day, module_part,
       COUNT(*) AS server_count,
       ROUND(SUM(revenue_usd), 2) AS total_revenue_usd,
       ROUND(AVG(CAST(revenue_usd AS double)), 2) AS avg_revenue_per_server,
       ROUND(AVG(CAST(payers AS double)), 2) AS avg_payers_per_server
FROM filled
GROUP BY 1,2,3
ORDER BY 1,2,3;
