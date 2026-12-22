SELECT coalesce(json_extract_scalar(attribute1,'$.activityCfgID'), activity_id) AS cfg, count(*) AS n, count(DISTINCT server_id) AS servers, max(created_at) AS seen_through
FROM v1090.ods_user_activity
WHERE partition_date ='{{day}}' {{event_window}}
AND (json_extract_scalar(attribute1,'$.activityCfgID') IN ('10072142','10072146','10072151','10072152','10072157','150901','10072301','10072149','10072150','10072147','10072148','10072154','10072155') OR activity_id IN ('10072142','10072146','10072151','10072152','10072157','150901','10072301','10072149','10072150','10072147','10072148','10072154','10072155'))
GROUP BY 1 ORDER BY 1