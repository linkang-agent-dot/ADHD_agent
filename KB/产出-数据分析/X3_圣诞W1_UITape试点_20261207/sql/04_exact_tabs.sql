SELECT from_page_id AS cfg, coalesce(json_extract_scalar(json_attrs,'$.source'),'unknown') AS source, count(*) AS tab_exposures,
 count(DISTINCT user_id) AS users, count_if(session_id IS NOT NULL AND session_id<>'') AS with_session,
 max(created_at) AS seen_through
FROM v1090.ods_pb_user_click
WHERE partition_date ='{{day}}' {{event_window}} AND test_flag=0 AND control_id='UIActvMain.ActivityTab'
 AND from_page_id IN ('10072142','10072146','10072149','10072150','10072151','10072152','10072157','150901','10072301','10072147','10072148','10072154','10072155')
GROUP BY 1,2 ORDER BY 1,2