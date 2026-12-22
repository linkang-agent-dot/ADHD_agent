-- Screen-level diagnosis only. Replace date and one window. Aggregate paths and 10x10 buckets only.
WITH t AS (
 SELECT user_id, json_extract_scalar(json_attrs,'$.text') AS txt
 FROM v1090.ods_pb_user_event
 WHERE partition_date='{{day}}' {{event_window}} AND event_name='ui_tape' AND test_flag=0 AND json_attrs LIKE '%{{window}}%'
), lines AS (
 SELECT user_id, split(line,chr(9)) AS f FROM t CROSS JOIN UNNEST(split(txt,chr(10))) AS u(line)
), nodes AS (
 SELECT user_id, element_at(f,2) AS typ,
  regexp_replace(element_at(f,4),'\[\d+\]|\d+$','#') AS path, element_at(f,7) AS flavor,
  CASE element_at(f,2) WHEN 'D' THEN element_at(f,5) WHEN 'R' THEN element_at(f,7) END AS pos
 FROM lines WHERE element_at(f,3)='{{window}}' AND element_at(f,2) IN ('D','Q','R')
), grid AS (
 SELECT *, least(9,try_cast(element_at(split(pos,','),1) AS integer)/100) AS grid_x,
   least(9,try_cast(element_at(split(pos,','),2) AS integer)/100) AS grid_y
 FROM nodes
)
SELECT typ,path,grid_x,grid_y,count(*) AS events,count(DISTINCT user_id) AS users
FROM grid
GROUP BY 1,2,3,4 HAVING count(DISTINCT user_id)>=5
ORDER BY events DESC LIMIT 50