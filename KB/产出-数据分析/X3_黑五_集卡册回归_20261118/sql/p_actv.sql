SELECT json_extract_scalar(attribute1,'$.activityCfgID') cfg, activity_type, substr(cast(created_at AS varchar),1,10) d, count(*) n, count(DISTINCT user_id) u, count(DISTINCT server_id) s, min(created_at) first_at
FROM v1090.ods_user_activity
WHERE partition_date BETWEEN '2026-11-12' AND '2026-11-18'
AND (attribute1 LIKE '%106113%' OR attribute1 LIKE '%106911%' OR attribute1 LIKE '%106153%')
GROUP BY 1,2,3 ORDER BY 1,3,2
