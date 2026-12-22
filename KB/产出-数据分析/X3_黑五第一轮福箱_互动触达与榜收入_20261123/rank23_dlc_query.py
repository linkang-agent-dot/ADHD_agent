import sys
from query import batch
sys.stdout.reconfigure(encoding='utf-8')
batch({
 'rank23_application_dlc':"SELECT event_name,json_extract_scalar(json_attrs,'$.res_version') res_version,count(*) n,min(created_at) first_t,max(created_at) last_t,min(substr(json_attrs,1,1000)) attrs FROM iceberg.v1090.ods_pb_client_application_log WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-23' AND user_id='2105947' AND created_at>=TIMESTAMP '2026-11-13 08:00:00' AND created_at<TIMESTAMP '2026-11-23 08:00:00' GROUP BY 1,2 ORDER BY n DESC",
 'rank23_crafting_tape_dlc':"SELECT event_name,json_extract_scalar(json_attrs,'$.res_version') res_version,count(*) n,min(created_at) first_t,max(created_at) last_t FROM iceberg.v1090.ods_pb_user_event WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-23' AND user_id='2105947' AND created_at>=TIMESTAMP '2026-11-13 08:00:00' AND created_at<TIMESTAMP '2026-11-23 08:00:00' AND event_name IN ('ui_tape','ui_win') AND json_attrs LIKE '%UIActvCrafting%' GROUP BY 1,2 ORDER BY n DESC"
})
