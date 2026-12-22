SELECT partition_date, event_name, test_flag, count(*) AS samples, approx_distinct(user_id) AS sample_users, max(created_at) AS last_created_at, max(etl_time) AS last_etl_time
FROM v1090.ods_pb_user_event
WHERE partition_date ='{{day}}' {{event_window}} AND event_name IN ('ui_win','ui_tape')
GROUP BY 1,2,3 ORDER BY 1,2,3