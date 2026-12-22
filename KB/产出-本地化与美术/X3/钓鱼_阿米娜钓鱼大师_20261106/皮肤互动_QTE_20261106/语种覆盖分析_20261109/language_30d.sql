WITH test_users AS (
    SELECT DISTINCT a.user_id FROM iceberg.v1090.dl_test_user a
), latest_login AS (
    SELECT a.user_id,
           max_by(coalesce(nullif(lower(trim(a.locale_language)), ''), 'unknown'), a.created_at) AS language
    FROM iceberg.v1090.ods_user_login a
    WHERE a.partition_date BETWEEN '2026-10-10' AND '2026-11-08'
      AND a.created_at >= TIMESTAMP '2026-10-10 00:00:00'
      AND a.created_at < TIMESTAMP '2026-11-09 00:00:00'
      AND a.user_id IS NOT NULL AND a.user_id <> ''
      AND NOT EXISTS (SELECT 1 FROM test_users t WHERE t.user_id=a.user_id)
    GROUP BY a.user_id
), paid_orders AS (
    SELECT a.user_id, a.order_id, max(a.pay_price) AS usd
    FROM iceberg.v1090.ods_user_order a
    WHERE a.partition_date BETWEEN '2026-10-10' AND '2026-11-08'
      AND a.created_at >= TIMESTAMP '2026-10-10 00:00:00'
      AND a.created_at < TIMESTAMP '2026-11-09 00:00:00'
      AND a.pay_status=1 AND a.pay_price>0
      AND NOT EXISTS (SELECT 1 FROM test_users t WHERE t.user_id=a.user_id)
    GROUP BY a.user_id, a.order_id
), payers AS (
    SELECT a.user_id, sum(a.usd) AS usd FROM paid_orders a GROUP BY a.user_id
)
SELECT coalesce(a.language, 'no_login_in_window') AS language,
       count(a.user_id) AS active_users,
       count(b.user_id) AS paying_users,
       coalesce(sum(b.usd),0) AS pay_usd
FROM latest_login a FULL OUTER JOIN payers b ON a.user_id=b.user_id
GROUP BY 1 ORDER BY active_users DESC
LIMIT 100