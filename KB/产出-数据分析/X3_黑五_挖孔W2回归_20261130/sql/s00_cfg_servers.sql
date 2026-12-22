SELECT json_extract_scalar(attribute1,'$.activityCfgID') cfg, activity_type,
       count(DISTINCT server_id) servers, count(DISTINCT user_id) users, min(created_at) first_t, max(created_at) last_t
FROM v1090.ods_user_activity
WHERE partition_date BETWEEN '2026-11-22' AND '2026-11-30'
  AND json_extract_scalar(attribute1,'$.activityCfgID') IN ('108502','102278','106031','101845','103913','101048','103740','103741','103745')
GROUP BY 1,2 ORDER BY 1,2
