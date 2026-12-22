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
core_orders AS (
    SELECT CAST(DATE(o.pay_time) AS varchar) AS natural_date,
           CAST(floor(date_diff('second', i.start_ts, o.pay_time) / 86400.0) AS integer) + 1 AS lifecycle_day,
           i.duration_days,
           o.server_id, o.user_id, o.pay_price
    FROM iceberg.v1090.dl_user_order o
    JOIN instances i
      ON o.server_id = i.server_id
     AND o.pay_time >= i.start_ts
     AND o.pay_time < i.end_ts
    WHERE o.partition_date BETWEEN '2026-08-17' AND '2026-08-23'
      AND o.pay_time >= TIMESTAMP '2026-08-17 00:00:00'
      AND o.pay_time < TIMESTAMP '2026-08-24 00:00:00'
      AND o.pay_price > 0
      AND (
          TRY_CAST(o.iap_id AS integer) BETWEEN 210601 AND 210632
          OR o.iap_id IN ('130020','130021','1002001')
      )
)
SELECT natural_date, lifecycle_day, duration_days,
       CASE WHEN lifecycle_day = duration_days THEN 'last_day' ELSE 'non_last_day' END AS day_type,
       ROUND(SUM(pay_price), 2) AS core_revenue_usd,
       COUNT(DISTINCT user_id) AS payers,
       COUNT(DISTINCT server_id) AS paid_servers
FROM core_orders
GROUP BY 1,2,3,4
ORDER BY 1,2,3;
