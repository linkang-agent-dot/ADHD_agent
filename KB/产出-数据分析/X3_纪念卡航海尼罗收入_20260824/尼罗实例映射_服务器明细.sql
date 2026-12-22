WITH raw_instances AS (
    SELECT server_id, activity_start_time AS start_ts, MAX(activity_end_time) AS end_ts
    FROM iceberg.v1090.ods_user_activity
    WHERE partition_date BETWEEN '2026-07-15' AND '2026-08-24'
      AND activity_type = '0'
      AND json_extract_scalar(attribute1, '$.activityCfgID') = '101023'
      AND activity_start_time >= TIMESTAMP '2026-07-15 00:00:00'
      AND activity_start_time < TIMESTAMP '2026-08-24 00:00:00'
    GROUP BY 1,2
),
instances AS (
    SELECT server_id, start_ts, end_ts,
           CAST(CEIL(date_diff('second', start_ts, end_ts) / 86400.0) AS integer) AS duration_days
    FROM (
        SELECT *, ROW_NUMBER() OVER (PARTITION BY server_id ORDER BY start_ts) AS rn
        FROM raw_instances
    )
    WHERE rn = 1
),
pay AS (
    SELECT i.server_id, i.start_ts, i.end_ts, i.duration_days,
           SUM(CASE WHEN o.pay_time >= TIMESTAMP '2026-08-17 00:00:00'
                     AND o.pay_time < TIMESTAMP '2026-08-20 00:00:00'
                     AND (TRY_CAST(o.iap_id AS integer) BETWEEN 210601 AND 210632
                          OR o.iap_id IN ('130020','130021','1002001'))
                    THEN o.pay_price ELSE 0 END) AS pre_core_revenue,
           SUM(CASE WHEN o.pay_time >= TIMESTAMP '2026-08-21 00:00:00'
                     AND o.pay_time < TIMESTAMP '2026-08-24 00:00:00'
                     AND (TRY_CAST(o.iap_id AS integer) BETWEEN 210601 AND 210632
                          OR o.iap_id IN ('130020','130021','1002001'))
                    THEN o.pay_price ELSE 0 END) AS post_core_revenue,
           SUM(CASE WHEN o.pay_time >= TIMESTAMP '2026-08-21 00:00:00'
                     AND o.pay_time < TIMESTAMP '2026-08-24 00:00:00'
                     AND (o.iap_id IN ('207102','207104','207106','207108','207110','207112',
                                      '280002','280004','280005')
                          OR TRY_CAST(o.iap_id AS integer) BETWEEN 2808012 AND 2808022)
                    THEN o.pay_price ELSE 0 END) AS post_child_revenue
    FROM instances i
    JOIN iceberg.v1090.dl_user_order o
      ON o.server_id = i.server_id
     AND o.pay_time >= i.start_ts
     AND o.pay_time < i.end_ts
     AND o.pay_time >= TIMESTAMP '2026-08-17 00:00:00'
     AND o.pay_time < TIMESTAMP '2026-08-24 00:00:00'
     AND o.pay_price > 0
    WHERE o.partition_date BETWEEN '2026-08-17' AND '2026-08-23'
      AND (
          TRY_CAST(o.iap_id AS integer) BETWEEN 210601 AND 210632
          OR o.iap_id IN ('130020','130021','1002001',
                          '207102','207104','207106','207108','207110','207112',
                          '280002','280004','280005')
          OR TRY_CAST(o.iap_id AS integer) BETWEEN 2808012 AND 2808022
      )
    GROUP BY 1,2,3,4
)
SELECT server_id, start_ts, end_ts, duration_days,
       ROUND(pre_core_revenue, 2) AS pre_core_revenue,
       ROUND(post_core_revenue, 2) AS post_core_revenue,
       ROUND(post_child_revenue, 2) AS post_child_revenue,
       CASE WHEN end_ts >= TIMESTAMP '2026-08-17 00:00:00'
                  AND end_ts < TIMESTAMP '2026-08-20 00:00:00'
            THEN 1 ELSE 0 END AS ended_in_pre_window,
       CASE WHEN end_ts >= TIMESTAMP '2026-08-21 00:00:00'
                  AND end_ts < TIMESTAMP '2026-08-24 00:00:00'
            THEN 1 ELSE 0 END AS ended_in_post_window
FROM pay
WHERE pre_core_revenue > 0 OR post_core_revenue > 0 OR post_child_revenue > 0
ORDER BY start_ts, server_id;
