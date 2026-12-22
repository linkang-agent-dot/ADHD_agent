-- Watermarks are observed maxima, not completeness guarantees. Use the default whole partition for these checks.
SELECT 'activity_participation' AS source,count(*) AS event_rows,max(created_at) AS last_created_at,max(etl_time) AS last_etl_time
FROM v1090.ods_user_activity WHERE partition_date='{{day}}' {{event_window}}
UNION ALL
SELECT 'activity_tab' AS source,count(*) AS event_rows,max(created_at) AS last_created_at,max(etl_time) AS last_etl_time
FROM v1090.ods_pb_user_click WHERE partition_date='{{day}}' {{event_window}} AND test_flag=0 AND control_id='UIActvMain.ActivityTab'