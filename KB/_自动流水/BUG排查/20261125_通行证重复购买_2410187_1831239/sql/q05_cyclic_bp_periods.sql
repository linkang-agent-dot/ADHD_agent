SELECT user_id, json_extract_scalar(attribute1,'$.activityCfgID') cfg, server_id, activity_start_time, activity_end_time, min(created_at) first_evt, max(created_at) last_evt, count(*) n
FROM iceberg.v1090.ods_user_activity
WHERE partition_date BETWEEN '2026-09-01' AND '2026-11-25' AND user_id IN ('2410187','1831239')
  AND json_extract_scalar(attribute1,'$.activityCfgID') IN ('102247','107003','107005','106512')
GROUP BY 1,2,3,4,5 ORDER BY 1,2,4
