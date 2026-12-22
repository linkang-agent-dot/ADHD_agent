SELECT
 CASE WHEN created_at < TIMESTAMP '2026-11-23 08:00:00' THEN 'W1'
      WHEN created_at < TIMESTAMP '2026-11-30 08:00:00' THEN 'W2' ELSE 'W3' END AS phase,
 from_page_id AS cfg, coalesce(json_extract_scalar(json_attrs,'$.source'),'unknown') AS src, count(*) AS tabs, count(DISTINCT user_id) AS users,
 min(created_at) AS first_seen,max(created_at) AS last_seen
FROM v1090.ods_pb_user_click
WHERE partition_date BETWEEN '2026-11-13' AND '2026-12-07'
 AND created_at >= TIMESTAMP '2026-11-13 08:00:00' AND created_at < TIMESTAMP '2026-12-07 08:00:00'
 AND test_flag=0 AND control_id='UIActvMain.ActivityTab' AND from_page_id IN ('101047','105017','108502','10072106','103791','106113','102815','102816','102817','102818','101841','101842','101843','101844','101845','10072111','101049','101051','101412','100691','150501','106911','103015','103016','103017','106111','106112','106153','100652','100657','103745','103746','10071708','101357','102267','102278','10072107','103794')
GROUP BY 1,2,3 ORDER BY 1,2,3