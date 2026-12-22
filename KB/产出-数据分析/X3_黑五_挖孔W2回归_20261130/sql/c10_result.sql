SELECT json_extract_scalar(attribute1,'$.activityCfgID') cfg, count(*) n, count(DISTINCT user_id) users, min(created_at) t0, max(created_at) t1
FROM v1090.ods_user_activity_result
WHERE partition_date BETWEEN '2026-11-23' AND '2026-12-01' AND json_extract_scalar(attribute1,'$.activityCfgID') IN ('101845','101048','103913','106031','102278','108502')
GROUP BY 1
