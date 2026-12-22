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
), r_snapshot AS (
 SELECT DISTINCT a.user_id,a.rlevel
 FROM iceberg.v1090.dl_user_rlevel_all_info a
 WHERE a.partition_date='2026-11-08' AND a.rlevel IN ('daR','chaoR')
)
SELECT b.rlevel,a.language,count(*) AS users
FROM latest_login a JOIN r_snapshot b ON a.user_id=b.user_id
GROUP BY 1,2 ORDER BY 1,3 DESC LIMIT 100