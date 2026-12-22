SELECT day_interval,count(*) n FROM iceberg.v1090.dl_user_login_sum
 WHERE partition_date='2026-11-01' GROUP BY 1 ORDER BY 1