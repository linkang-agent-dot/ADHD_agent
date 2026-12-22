SELECT count(distinct user_id) mau, count(distinct case when partition_date>='2026-10-12' then user_id end) wau, count(distinct case when partition_date='2026-10-18' then user_id end) dau
FROM v1090.ods_user_login WHERE partition_date BETWEEN '2026-09-19' AND '2026-10-18'
