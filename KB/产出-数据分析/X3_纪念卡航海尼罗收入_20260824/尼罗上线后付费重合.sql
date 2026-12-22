WITH raw_instances AS (
    SELECT server_id, activity_start_time AS start_ts, MAX(activity_end_time) AS end_ts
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
user_pay AS (
    SELECT o.user_id,
           SUM(CASE WHEN TRY_CAST(o.iap_id AS integer) BETWEEN 210601 AND 210632
                      OR o.iap_id IN ('130020','130021','1002001')
                    THEN o.pay_price ELSE 0 END) AS core_revenue,
           SUM(CASE WHEN o.iap_id IN ('207102','207104','207106','207108','207110','207112',
                                     '280002','280004','280005')
                      OR TRY_CAST(o.iap_id AS integer) BETWEEN 2808012 AND 2808022
                    THEN o.pay_price ELSE 0 END) AS child_revenue
    FROM iceberg.v1090.dl_user_order o
    JOIN instances i
      ON o.server_id = i.server_id
     AND o.pay_time >= i.start_ts
     AND o.pay_time < i.end_ts
    WHERE o.partition_date BETWEEN '2026-08-21' AND '2026-08-23'
      AND o.pay_time >= TIMESTAMP '2026-08-21 00:00:00'
      AND o.pay_time < TIMESTAMP '2026-08-24 00:00:00'
      AND o.pay_price > 0
      AND (
          TRY_CAST(o.iap_id AS integer) BETWEEN 210601 AND 210632
          OR o.iap_id IN ('130020','130021','1002001',
                          '207102','207104','207106','207108','207110','207112',
                          '280002','280004','280005')
          OR TRY_CAST(o.iap_id AS integer) BETWEEN 2808012 AND 2808022
      )
    GROUP BY 1
)
SELECT CASE
           WHEN core_revenue > 0 AND child_revenue > 0 THEN 'both'
           WHEN core_revenue > 0 THEN 'core_only'
           ELSE 'child_only'
       END AS payer_segment,
       COUNT(*) AS payers,
       ROUND(SUM(core_revenue), 2) AS core_revenue_usd,
       ROUND(SUM(child_revenue), 2) AS child_revenue_usd,
       ROUND(SUM(core_revenue + child_revenue), 2) AS total_revenue_usd
FROM user_pay
GROUP BY 1
ORDER BY 1;
