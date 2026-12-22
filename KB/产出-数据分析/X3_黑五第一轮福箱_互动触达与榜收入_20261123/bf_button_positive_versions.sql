WITH t AS (
      SELECT user_id,created_at,json_extract_scalar(json_attrs,'$.res_version') res_version,
      json_extract_scalar(json_attrs,'$.text') txt FROM iceberg.v1090.ods_pb_user_event
      WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-23' AND created_at>=TIMESTAMP '2026-11-13 08:00:00' AND created_at<TIMESTAMP '2026-11-23 08:00:00' AND event_name='ui_tape' AND json_attrs LIKE '%UIActvCrafting%' AND json_attrs LIKE '%BtnInteractPreview%'
    ), l AS (
      SELECT user_id,created_at,res_version,split(line,chr(9)) f
      FROM t CROSS JOIN UNNEST(split(txt,chr(10))) AS u(line)
    ), f AS (
      SELECT user_id,created_at,res_version,element_at(f,2) typ,element_at(f,3) win,element_at(f,4) path
      FROM l WHERE cardinality(f)>=3
    ) SELECT res_version,count(distinct user_id) users,count(*) clicks,
 min(created_at) first_t,max(created_at) last_t FROM f
 WHERE win='UIActvCrafting' AND typ='C' AND path LIKE '%/BtnInteractPreview'
 GROUP BY 1 ORDER BY 1