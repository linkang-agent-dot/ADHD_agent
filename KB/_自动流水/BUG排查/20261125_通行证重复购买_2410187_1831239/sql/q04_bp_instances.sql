SELECT user_id, server_id, json_extract_scalar(attribute1,'$.activityCfgID') cfg, activity_id, activity_type, min(activity_start_time) start_t, max(activity_end_time) end_t, min(created_at) first_evt, max(created_at) last_evt, count(*) n
FROM iceberg.v1090.ods_user_activity
WHERE partition_date BETWEEN '2026-09-01' AND '2026-11-25' AND user_id IN ('2410187','1831239')
  AND json_extract_scalar(attribute1,'$.activityCfgID') IN ('102240','102242','102247','107003','107004','107005','102253','102254','106508','106511','106512','102268','102269')
GROUP BY 1,2,3,4,5 ORDER BY 1,3,6
