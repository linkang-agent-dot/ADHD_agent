WITH l AS (SELECT user_id, max_by(server_id, created_at) sid, count(distinct partition_date) d30,
              count(distinct case when partition_date>='2026-10-12' then partition_date end) d7, max(partition_date) last_d, min(partition_date) first_d30
           FROM v1090.ods_user_login WHERE partition_date BETWEEN '2026-09-19' AND '2026-10-18' GROUP BY 1 HAVING mod(TRY_CAST(user_id AS bigint),5)=4),
r AS (SELECT CAST(user_id AS varchar) user_id, max_by(rlevel, partition_date) rlevel FROM v1090.dl_user_rlevel_all_info WHERE partition_date='2026-10-18' GROUP BY 1),
p AS (SELECT user_id, sum(pay_price) pay30 FROM v1090.ods_user_order WHERE pay_status=1 AND partition_date BETWEEN '2026-09-19' AND '2026-10-18' GROUP BY 1)
SELECT l.user_id, l.sid, l.d30, l.d7, l.last_d, r.rlevel, coalesce(p.pay30,0) pay30
FROM l LEFT JOIN r ON l.user_id=r.user_id LEFT JOIN p ON l.user_id=p.user_id
