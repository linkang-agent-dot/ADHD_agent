SELECT count(distinct server_id) n, min(server_id) mn, max(server_id) mx FROM v1090.ods_user_login WHERE partition_date BETWEEN '2026-09-19' AND '2026-10-18'
