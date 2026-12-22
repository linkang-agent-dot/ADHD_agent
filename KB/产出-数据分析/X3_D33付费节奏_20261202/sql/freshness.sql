SELECT 'order' src,partition_date,count(*) n,cast(max(created_at) as varchar) max_ts FROM v1090.ods_user_order WHERE partition_date BETWEEN '2026-11-29' AND '2026-12-02' GROUP BY 1,2 UNION ALL
SELECT 'login',partition_date,count(*),cast(max(created_at) as varchar) FROM v1090.ods_user_login WHERE partition_date BETWEEN '2026-11-29' AND '2026-12-02' GROUP BY 1,2 ORDER BY 1,2
