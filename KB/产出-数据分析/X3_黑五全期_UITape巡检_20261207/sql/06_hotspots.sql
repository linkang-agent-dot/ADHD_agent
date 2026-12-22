-- One backend-confirmed active day, screen clues only. Do not attribute generic subwindows to an activity.
WITH t AS (
 SELECT user_id,json_extract_scalar(json_attrs,'$.text') AS txt
 FROM v1090.ods_pb_user_event
 WHERE partition_date BETWEEN '{{start}}' AND '{{end}}'
 AND created_at >= TIMESTAMP '{{start}} 08:00:00' AND created_at < TIMESTAMP '{{end}} 08:00:00'
 AND test_flag=0 AND event_name='ui_tape' AND json_attrs LIKE '%{{win}}%'
), l AS (
 SELECT user_id,split(line,chr(9)) AS f FROM t CROSS JOIN UNNEST(split(txt,chr(10))) AS u(line)
), nodes AS (
 SELECT user_id,element_at(f,2) AS typ,coalesce(nullif(regexp_replace(element_at(f,4),'\[\d+\]|\d+$','#'),''),'[empty]') AS path,
 CASE WHEN element_at(f,2)='R' THEN element_at(f,6) WHEN element_at(f,2)='D' THEN coalesce(element_at(f,7),'') ELSE '' END AS detail
 FROM l WHERE element_at(f,3)='{{win}}' AND element_at(f,2) IN ('D','Q','R','C')
), counts AS (
 SELECT typ,path,detail,count(*) AS events,count(DISTINCT user_id) AS users
 FROM nodes GROUP BY 1,2,3 HAVING count(DISTINCT user_id)>=8
), rank_nodes AS (
 SELECT *,row_number() OVER(PARTITION BY typ ORDER BY users DESC, events DESC,path, detail) AS top_n FROM counts
)
SELECT typ,path,detail,events,users FROM rank_nodes WHERE top_n<=12 ORDER BY typ,top_n