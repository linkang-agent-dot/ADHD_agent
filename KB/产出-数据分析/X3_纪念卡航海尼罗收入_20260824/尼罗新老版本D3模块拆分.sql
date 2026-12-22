WITH cohorts(version_group, server_id, start_ts) AS (
    VALUES
        ('旧版老服', '2440', TIMESTAMP '2026-08-01 08:00:00'),
        ('旧版老服', '2450', TIMESTAMP '2026-08-01 08:00:00'),
        ('旧版老服', '2460', TIMESTAMP '2026-08-03 08:00:00'),
        ('旧版老服', '2470', TIMESTAMP '2026-08-03 08:00:00'),
        ('旧版老服', '2480', TIMESTAMP '2026-08-05 08:00:00'),
        ('旧版老服', '2490', TIMESTAMP '2026-08-05 08:00:00'),
        ('新版新服', '2660', TIMESTAMP '2026-08-21 08:00:00'),
        ('新版新服', '2670', TIMESTAMP '2026-08-21 08:00:00')
),
parts(module_part) AS (
    VALUES ('原有尼罗主模块'), ('尼罗航海/纪念卡子模块')
),
pay AS (
    SELECT
        c.version_group,
        c.server_id,
        CASE
            WHEN TRY_CAST(o.iap_id AS integer) BETWEEN 210601 AND 210632
              OR o.iap_id IN ('130020','130021','1002001')
                THEN '原有尼罗主模块'
            WHEN o.iap_id IN ('207102','207104','207106','207108','207110','207112',
                              '280002','280004','280005')
              OR TRY_CAST(o.iap_id AS integer) BETWEEN 2808012 AND 2808022
                THEN '尼罗航海/纪念卡子模块'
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
    GROUP BY 1,2,3
),
per_server AS (
    SELECT c.version_group, c.server_id, p.module_part,
           COALESCE(x.revenue_usd, DECIMAL '0') AS revenue_usd,
           COALESCE(x.payers, 0) AS payers
    FROM cohorts c
    CROSS JOIN parts p
    LEFT JOIN pay x
      ON x.version_group = c.version_group
     AND x.server_id = c.server_id
     AND x.module_part = p.module_part
)
SELECT version_group, module_part,
       COUNT(*) AS server_count,
       ROUND(SUM(revenue_usd), 2) AS total_revenue_usd,
       ROUND(AVG(CAST(revenue_usd AS double)), 2) AS avg_revenue_per_server,
       ROUND(AVG(CAST(payers AS double)), 2) AS avg_payers_per_server
FROM per_server
GROUP BY 1,2
ORDER BY 1,2;
