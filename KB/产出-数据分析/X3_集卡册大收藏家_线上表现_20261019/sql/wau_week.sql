SELECT date_format(date_trunc('week', date(partition_date)),'%Y-%m-%d') wk, count(distinct user_id) wau
FROM v1090.ods_user_login WHERE partition_date BETWEEN '2026-06-01' AND '2026-10-18' GROUP BY 1 ORDER BY 1
