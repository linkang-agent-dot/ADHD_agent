WITH r AS (
  SELECT partition_date,user_id,rlevel
  FROM iceberg.v1090.dl_user_rlevel_all_info
  WHERE partition_date BETWEEN '2026-10-10' AND '2026-11-08'
), grouped AS (
  SELECT partition_date,user_id,count(*) n,count(DISTINCT rlevel) labels
  FROM r GROUP BY 1,2
)
SELECT 'daily_distribution' section,partition_date,rlevel,count(*) records,
       count(DISTINCT user_id) users
FROM r GROUP BY 1,2,3
UNION ALL
SELECT 'duplicate_audit' section,partition_date,'' rlevel,
       count_if(n>1) records,count_if(labels>1) users
FROM grouped GROUP BY 1,2,3
ORDER BY 1,2,3
