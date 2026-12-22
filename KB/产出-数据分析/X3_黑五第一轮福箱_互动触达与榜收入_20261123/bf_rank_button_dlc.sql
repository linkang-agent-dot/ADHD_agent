WITH t AS (
      SELECT user_id,created_at,json_extract_scalar(json_attrs,'$.res_version') res_version,
      json_extract_scalar(json_attrs,'$.text') txt FROM iceberg.v1090.ods_pb_user_event
      WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-23' AND created_at>=TIMESTAMP '2026-11-13 08:00:00' AND created_at<TIMESTAMP '2026-11-23 08:00:00' AND event_name='ui_tape' AND json_attrs LIKE '%UIActvCrafting%' AND user_id IN ('2699249','2475733','1687265','2193556','2117087','2743737','2788609','2362928','2729131','1827009','1717540','2684489','922506','2623769','2011041','2167197','2676354','2439630','2633838','2598801','2747864','1966217','2105947','1859440','2438766','1766059','1719194','2744507','2669473','2090027','2742497','2290109','1888418','2234406','934998','2099114','1799726','2196732','90313','729515','1580379','1044041')
    ), l AS (
      SELECT user_id,created_at,res_version,split(line,chr(9)) f
      FROM t CROSS JOIN UNNEST(split(txt,chr(10))) AS u(line)
    ), f AS (
      SELECT user_id,created_at,res_version,element_at(f,2) typ,element_at(f,3) win,element_at(f,4) path
      FROM l WHERE cardinality(f)>=3
    ) SELECT user_id,res_version,count(*) observed_lines,
 count_if(typ='C' AND path LIKE '%/BtnInteractPreview') clicks,
 min(created_at) first_t,max(created_at) last_t,
 min(CASE WHEN typ='C' AND path LIKE '%/BtnInteractPreview' THEN created_at END) first_click
 FROM f WHERE win='UIActvCrafting' GROUP BY 1,2 ORDER BY 1,first_t