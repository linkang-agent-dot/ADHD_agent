SELECT json_extract_scalar(attribute1,'$.activityCfgID') AS cfg,server_id,activity_id,
       min(activity_start_time) AS start_at,max(activity_end_time) AS end_at,
       min(created_at) AS first_seen,max(created_at) AS last_seen,
       count(DISTINCT user_id) AS initialized_users
FROM iceberg.v1090.ods_user_activity
WHERE partition_date>='2026-10-15' AND partition_date<='2026-11-05'
 AND activity_type='0'
 AND json_extract_scalar(attribute1,'$.activityCfgID') IN
 ('102801','102802','102803','102804','102805','102806','102807','102808','102809',
  '102810','102811','102812','102813','102814','102815','102816','102817','102818')
GROUP BY 1,2,3 ORDER BY 1,2,4
