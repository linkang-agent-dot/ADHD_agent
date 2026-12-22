WITH a AS (
 SELECT coalesce(try(json_extract_scalar(attribute1,'$.activityCfgID')),activity_id) AS cfg,
 user_id,server_id,created_at,activity_start_time,activity_end_time
 FROM v1090.ods_user_activity
 WHERE partition_date BETWEEN '2026-11-13' AND '2026-12-07'
 AND created_at >= TIMESTAMP '2026-11-13 08:00:00' AND created_at < TIMESTAMP '2026-12-07 08:00:00'
), c AS (
 SELECT user_id,from_page_id AS cfg,created_at,json_extract_scalar(json_attrs,'$.source') AS src
 FROM v1090.ods_pb_user_click
 WHERE partition_date BETWEEN '2026-11-13' AND '2026-12-07'
 AND created_at >= TIMESTAMP '2026-11-13 08:00:00' AND created_at < TIMESTAMP '2026-12-07 08:00:00'
 AND control_id='UIActvMain.ActivityTab' AND test_flag=0
), g AS (
 SELECT cfg,count(DISTINCT server_id) AS activity_servers,count(DISTINCT user_id) AS activity_users,
 min(activity_start_time) AS first_instance_start,max(activity_end_time) AS last_instance_end
 FROM a WHERE cfg IN ('106150','106151','106152','103740','103741','103792','103793','103795','101048','106031','102268','102269','102277','102276','10072108','10072109') GROUP BY 1
), t AS (
 SELECT cfg,count(*) AS tab_events,count_if(src='click') AS clicked,count(DISTINCT user_id) AS tab_users,
 min(created_at) AS first_tab,max(created_at) AS last_tab FROM c WHERE cfg IN ('106150','106151','106152','103740','103741','103792','103793','103795','101048','106031','102268','102269','102277','102276','10072108','10072109') GROUP BY 1
)
SELECT coalesce(g.cfg,t.cfg) AS cfg,activity_servers,activity_users,first_instance_start,last_instance_end,tab_events,clicked,tab_users,first_tab,last_tab
FROM g FULL OUTER JOIN t ON t.cfg=g.cfg ORDER BY 1