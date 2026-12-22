SELECT sid,count(*) n,count(distinct user_id) users,min(json_extract_scalar(json_attrs,'$.gs')) gs
FROM iceberg.v1090.ods_pb_user_event
WHERE partition_date='2026-11-22' AND event_name='ui_win'
AND json_extract_scalar(json_attrs,'$.win')='UIActvCrafting'
GROUP BY 1 ORDER BY n DESC LIMIT 110
