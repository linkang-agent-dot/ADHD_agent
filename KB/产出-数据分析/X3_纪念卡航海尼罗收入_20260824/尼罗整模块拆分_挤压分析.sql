WITH raw_instances AS (
    SELECT
        server_id,
        activity_start_time AS start_ts,
        MAX(activity_end_time) AS end_ts
    FROM iceberg.v1090.ods_user_activity
    WHERE partition_date BETWEEN '2026-08-01' AND '2026-08-24'
      AND activity_type = '0'
      AND json_extract_scalar(attribute1, '$.activityCfgID') = '101023'
      AND activity_start_time >= TIMESTAMP '2026-08-01 00:00:00'
      AND activity_start_time < TIMESTAMP '2026-08-24 00:00:00'
    GROUP BY 1,2
),
instances AS (
    SELECT server_id, start_ts, end_ts
    FROM (
        SELECT *, ROW_NUMBER() OVER (PARTITION BY server_id ORDER BY start_ts) AS rn
        FROM raw_instances
    )
    WHERE rn = 1
),
orders AS (
    SELECT
        CAST(DATE(o.pay_time) AS varchar) AS natural_date,
        o.server_id,
        o.user_id,
        o.pay_price,
        CASE
            WHEN TRY_CAST(o.iap_id AS integer) BETWEEN 210601 AND 210632
              OR o.iap_id IN ('130020','130021','1002001')
                THEN '原有尼罗主模块'
            WHEN o.iap_id IN ('207102','207104','207106','207108','207110','207112',
                              '280002','280004','280005')
              OR TRY_CAST(o.iap_id AS integer) BETWEEN 2808012 AND 2808022
                THEN '尼罗航海/纪念卡子模块'
        END AS module_part
    FROM iceberg.v1090.dl_user_order o
    JOIN instances i
      ON o.server_id = i.server_id
     AND o.pay_time >= i.start_ts
     AND o.pay_time < i.end_ts
    WHERE o.partition_date BETWEEN '2026-08-10' AND '2026-08-23'
      AND o.pay_time >= TIMESTAMP '2026-08-10 00:00:00'
      AND o.pay_time < TIMESTAMP '2026-08-24 00:00:00'
      AND o.pay_price > 0
      AND (
          TRY_CAST(o.iap_id AS integer) BETWEEN 210601 AND 210632
          OR o.iap_id IN ('130020','130021','1002001',
                          '207102','207104','207106','207108','207110','207112',
                          '280002','280004','280005')
          OR TRY_CAST(o.iap_id AS integer) BETWEEN 2808012 AND 2808022
      )
)
SELECT natural_date, module_part,
       ROUND(SUM(pay_price), 2) AS revenue_usd,
       COUNT(DISTINCT user_id) AS payers,
       COUNT(DISTINCT server_id) AS paid_servers
FROM orders
GROUP BY 1,2
ORDER BY 1,2;
