SELECT server_id, min(partition_date) d0, min(min_register_time) r0 FROM v1090.dl_server_login_info GROUP BY 1 ORDER BY 1
