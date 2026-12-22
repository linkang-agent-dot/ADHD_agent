SELECT partition_date,count(*) rows,count(distinct user_id) users
   FROM iceberg.v1090.dl_user_rlevel_all_info
   WHERE partition_date=(SELECT max(partition_date) FROM iceberg.v1090.dl_user_rlevel_all_info WHERE partition_date<='2026-10-22')
   GROUP BY 1