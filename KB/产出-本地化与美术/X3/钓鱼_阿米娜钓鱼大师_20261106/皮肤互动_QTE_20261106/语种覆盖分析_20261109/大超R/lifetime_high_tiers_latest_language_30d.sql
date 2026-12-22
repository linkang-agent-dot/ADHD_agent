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
), pay_snapshot AS (
 SELECT a.user_id,max(a.pay_price) AS lifetime_usd
 FROM iceberg.v1090.dl_user_pay_info a
 WHERE a.partition_date='2026-11-08'
 GROUP BY a.user_id
)
SELECT CASE WHEN b.lifetime_usd>=30000 THEN 'lifetime_30000_plus' ELSE 'lifetime_5000_to_29999' END AS tier,
       a.language, count(*) AS users
FROM latest_login a JOIN pay_snapshot b ON a.user_id=b.user_id
WHERE b.lifetime_usd>=5000
GROUP BY 1,2 ORDER BY 1,3 DESC LIMIT 100