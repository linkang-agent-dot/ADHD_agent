WITH cohorts(activity_key, version_key, server_id, start_ts, pre_date) AS (
    VALUES
        ('voyage', 'old', '2520', TIMESTAMP '2026-08-01 08:00:00', '2026-07-31'),
        ('voyage', 'old', '2530', TIMESTAMP '2026-08-01 08:00:00', '2026-07-31'),
        ('voyage', 'old', '2540', TIMESTAMP '2026-08-03 08:00:00', '2026-08-02'),
        ('voyage', 'old', '2550', TIMESTAMP '2026-08-03 08:00:00', '2026-08-02'),
        ('voyage', 'old', '2560', TIMESTAMP '2026-08-05 08:00:00', '2026-08-04'),
        ('voyage', 'old', '2570', TIMESTAMP '2026-08-05 08:00:00', '2026-08-04'),
        ('voyage', 'old', '2580', TIMESTAMP '2026-08-07 08:00:00', '2026-08-06'),
        ('voyage', 'old', '2590', TIMESTAMP '2026-08-07 08:00:00', '2026-08-06'),
        ('voyage', 'old', '2600', TIMESTAMP '2026-08-09 08:00:00', '2026-08-08'),
        ('voyage', 'old', '2610', TIMESTAMP '2026-08-09 08:00:00', '2026-08-08'),
        ('voyage', 'old', '2620', TIMESTAMP '2026-08-11 08:00:00', '2026-08-10'),
        ('voyage', 'old', '2630', TIMESTAMP '2026-08-11 08:00:00', '2026-08-10'),
        ('voyage', 'old', '2640', TIMESTAMP '2026-08-13 08:00:00', '2026-08-12'),
        ('voyage', 'old', '2650', TIMESTAMP '2026-08-13 08:00:00', '2026-08-12'),
        ('voyage', 'old', '2660', TIMESTAMP '2026-08-15 08:00:00', '2026-08-14'),
        ('voyage', 'old', '2670', TIMESTAMP '2026-08-15 08:00:00', '2026-08-14'),
        ('voyage', 'new', '2700', TIMESTAMP '2026-08-21 08:00:00', '2026-08-20'),
        ('nile', 'old', '2440', TIMESTAMP '2026-08-01 08:00:00', '2026-07-31'),
        ('nile', 'old', '2450', TIMESTAMP '2026-08-01 08:00:00', '2026-07-31'),
        ('nile', 'old', '2460', TIMESTAMP '2026-08-03 08:00:00', '2026-08-02'),
        ('nile', 'old', '2470', TIMESTAMP '2026-08-03 08:00:00', '2026-08-02'),
        ('nile', 'old', '2480', TIMESTAMP '2026-08-05 08:00:00', '2026-08-04'),
        ('nile', 'old', '2490', TIMESTAMP '2026-08-05 08:00:00', '2026-08-04'),
        ('nile', 'new', '2660', TIMESTAMP '2026-08-21 08:00:00', '2026-08-20'),
        ('nile', 'new', '2670', TIMESTAMP '2026-08-21 08:00:00', '2026-08-20')
),
r_snapshot AS (
    SELECT DISTINCT d.pre_date, r.user_id
    FROM (SELECT DISTINCT pre_date FROM cohorts) d
    JOIN iceberg.v1090.dl_user_rlevel_all_info r
      ON r.partition_date = d.pre_date
     AND r.game_cd = 1090
     AND r.rlevel = 'chaoR'
),
module_orders AS (
    SELECT c.activity_key, c.version_key, c.server_id, o.user_id, o.pay_price,
           CASE WHEN r.user_id IS NOT NULL THEN 1 ELSE 0 END AS is_super_r
    FROM cohorts c
    JOIN iceberg.v1090.dl_user_order o
      ON o.server_id = c.server_id
     AND o.pay_time >= c.start_ts
     AND o.pay_time < c.start_ts + INTERVAL '3' DAY
     AND o.pay_price > 0
    LEFT JOIN r_snapshot r
      ON r.pre_date = c.pre_date
     AND r.user_id = o.user_id
    WHERE o.partition_date BETWEEN '2026-08-01' AND '2026-08-24'
      AND (
          (c.activity_key = 'voyage' AND (
              o.iap_id IN ('207102','207104','207106','207108','207110','207112',
                           '280003','280006','280007')
              OR TRY_CAST(o.iap_id AS integer) BETWEEN 2804001 AND 2804011
          ))
          OR
          (c.activity_key = 'nile' AND (
              TRY_CAST(o.iap_id AS integer) BETWEEN 210601 AND 210632
              OR o.iap_id IN ('130020','130021','1002001',
                              '207102','207104','207106','207108','207110','207112',
                              '280002','280004','280005')
              OR TRY_CAST(o.iap_id AS integer) BETWEEN 2808012 AND 2808022
          ))
      )
)
SELECT activity_key, version_key,
       ROUND(SUM(pay_price), 2) AS module_revenue_usd,
       COUNT(DISTINCT user_id) AS module_payers,
       ROUND(SUM(CASE WHEN is_super_r = 1 THEN pay_price ELSE 0 END), 2) AS super_r_revenue_usd,
       COUNT(DISTINCT CASE WHEN is_super_r = 1 THEN user_id END) AS super_r_payers,
       ROUND(
           SUM(CASE WHEN is_super_r = 1 THEN pay_price ELSE 0 END)
           / NULLIF(COUNT(DISTINCT CASE WHEN is_super_r = 1 THEN user_id END), 0),
           2
       ) AS super_r_arppu_usd,
       ROUND(100.0 * SUM(CASE WHEN is_super_r = 1 THEN pay_price ELSE 0 END) / NULLIF(SUM(pay_price), 0), 2)
           AS super_r_revenue_share_pct
FROM module_orders
GROUP BY 1,2
ORDER BY 1,2;
