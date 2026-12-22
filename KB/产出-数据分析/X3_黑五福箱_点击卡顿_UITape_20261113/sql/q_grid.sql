WITH t AS (
  SELECT user_id, json_extract_scalar(json_attrs,'$.text') txt
  FROM v1090.ods_pb_user_event
  WHERE partition_date='2026-11-13' AND event_name='ui_tape' AND json_attrs LIKE '%UIActvCrafting%'
), l AS (
  SELECT user_id, split(line, chr(9)) f FROM t CROSS JOIN UNNEST(split(txt, chr(10))) AS u(line)
), d AS (
  SELECT user_id, f[4] path, cast(split(f[5],',')[1] as integer)/200 gx, cast(split(f[5],',')[2] as integer)/200 gy
  FROM l WHERE cardinality(f)>=5 AND f[2]='D' AND f[3]='UIActvCrafting' AND f[4] IN ('Root/BG','Root/Sp_Mask') AND f[5] LIKE '%,%'
)
SELECT path, gy, gx, count(*) n, count(distinct user_id) users FROM d GROUP BY 1,2,3 ORDER BY 1, 4 DESC
