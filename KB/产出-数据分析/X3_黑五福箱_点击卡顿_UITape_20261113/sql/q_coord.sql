WITH t AS (
  SELECT user_id, json_extract_scalar(json_attrs,'$.text') txt
  FROM v1090.ods_pb_user_event
  WHERE partition_date='2026-11-13' AND event_name='ui_tape' AND json_attrs LIKE '%UIActvCrafting%'
), l AS (
  SELECT user_id, split(line, chr(9)) f FROM t CROSS JOIN UNNEST(split(txt, chr(10))) AS u(line)
)
SELECT f[4] path, f[5] coord_sample, count(*) n
FROM l WHERE cardinality(f)>=5 AND f[2]='D' AND f[3]='UIActvCrafting' AND f[4] IN ('Root/BG','Root/Sp_Mask')
GROUP BY 1,2 ORDER BY 3 DESC LIMIT 15
