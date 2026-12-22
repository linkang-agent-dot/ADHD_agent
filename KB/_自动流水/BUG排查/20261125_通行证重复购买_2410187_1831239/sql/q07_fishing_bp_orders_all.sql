SELECT iap_id, count(*) n, count(distinct user_id) users, min(created_at) first_at, max(created_at) last_at,
  sum(case when user_id IN ('2410187','1831239') then 1 else 0 end) n_target
FROM iceberg.v1090.ods_user_order
WHERE partition_date BETWEEN '2026-10-01' AND '2026-11-26'
  AND (iap_id BETWEEN '4903063' AND '4903135')
GROUP BY 1 ORDER BY 1
