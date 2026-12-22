WITH a AS (
 SELECT coalesce(try(json_extract_scalar(attribute1,'$.activityCfgID')),activity_id) AS cfg,
 user_id,server_id,created_at,activity_start_time,activity_end_time
 FROM v1090.ods_user_activity
 WHERE partition_date BETWEEN '2026-11-13' AND '2026-12-07'
 AND created_at >= TIMESTAMP '2026-11-13 08:00:00' AND created_at < TIMESTAMP '2026-12-07 08:00:00'
)
SELECT cfg, count(*) AS events,count(DISTINCT server_id) AS servers,count(DISTINCT user_id) AS users,
 min(created_at) AS first_seen,max(created_at) AS last_seen,
 min(activity_start_time) AS first_instance_start,max(activity_start_time) AS last_instance_start,
 min(activity_end_time) AS first_instance_end,max(activity_end_time) AS last_instance_end
FROM a WHERE cfg IN ('101047','105017','108502','10072106','103791','106113','102815','102816','102817','102818','101841','101842','101843','101844','101845','10072111','101049','101051','101412','100691','150501','106911','103015','103016','103017','106111','106112','106153','100652','100657','103745','103746','10071708','101357','102267','102278','10072107','103794') GROUP BY 1 ORDER BY 1