WITH cohort AS (
 SELECT DISTINCT user_id FROM iceberg.v1090.ods_user_activity
 WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-23'
 AND activity_id='7707290246860505093'
), t AS (
 SELECT user_id,created_at,json_extract_scalar(json_attrs,'$.text') txt
 FROM iceberg.v1090.ods_pb_user_event
 WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-23'
 AND created_at>=TIMESTAMP '2026-11-13 08:00:00'
 AND created_at<TIMESTAMP '2026-11-23 08:00:00'
 AND event_name='ui_tape' AND json_attrs LIKE '%UIActvCrafting%'
 AND user_id IN (SELECT user_id FROM cohort)
), l AS (
 SELECT user_id,created_at,split(line,chr(9)) f
 FROM t CROSS JOIN UNNEST(split(txt,chr(10))) AS u(line)
), f AS (
 SELECT user_id,created_at,date_format(created_at-INTERVAL '8' HOUR,'%Y-%m-%d') day,
 element_at(f,2) typ,element_at(f,3) win,element_at(f,4) path
 FROM l WHERE cardinality(f)>=3
)
SELECT coalesce(day,'ALL') d,count(distinct user_id) visitors,
count(distinct CASE WHEN typ='C' AND path LIKE '%/BtnInteractPreview' THEN user_id END) clickers,
count_if(typ='C' AND path LIKE '%/BtnInteractPreview') clicks,count_if(typ='W') visits
FROM f WHERE win='UIActvCrafting' GROUP BY GROUPING SETS ((day),()) ORDER BY d