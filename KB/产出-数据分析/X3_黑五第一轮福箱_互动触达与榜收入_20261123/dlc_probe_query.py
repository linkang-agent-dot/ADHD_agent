import json,sys
from query import ROOT,batch
sys.stdout.reconfigure(encoding='utf-8')
players=json.loads((ROOT/'rank_interact_unlock_summary.json').read_text(encoding='utf-8'))['rows']
owners=[r for r in players if r['supreme_skin_confirmed']]
ids=','.join("'"+r['user_id']+"'" for r in owners)
jobs={
 'login_schema':'SHOW COLUMNS FROM iceberg.v1090.ods_user_login',
 'bf_owner_dlc_activity':f"SELECT user_id,json_extract_scalar(json_attrs,'$.res_version') res_version,count(*) n,min(created_at) first_t,max(created_at) last_t FROM iceberg.v1090.ods_pb_client_application_log WHERE partition_date='2026-11-23' AND created_at>=TIMESTAMP '2026-11-23 08:00:00' AND created_at<TIMESTAMP '2026-11-23 16:34:44' AND user_id IN ({ids}) GROUP BY 1,2 ORDER BY 1,3 DESC",
 'bf_owner_video_dlc':f"SELECT user_id,event_name,json_extract_scalar(json_attrs,'$.urlPath') path,json_extract_scalar(json_attrs,'$.res_version') res_version,count(*) n,min(created_at) first_t,max(created_at) last_t,min(json_attrs) attrs FROM iceberg.v1090.ods_pb_client_application_log WHERE partition_date='2026-11-23' AND created_at>=TIMESTAMP '2026-11-23 08:00:00' AND created_at<TIMESTAMP '2026-11-23 16:34:44' AND user_id IN ({ids}) AND event_name LIKE 'Video_%' GROUP BY 1,2,3,4 ORDER BY 1,2,3",
 'bf_owner_club_events':f"SELECT user_id,event_name,json_extract_scalar(json_attrs,'$.heroCfgID') hero_id,json_extract_scalar(json_attrs,'$.button') button,json_extract_scalar(json_attrs,'$.res_version') res_version,count(*) n,min(created_at) first_t,max(created_at) last_t,min(json_attrs) attrs FROM iceberg.v1090.ods_pb_client_application_log WHERE partition_date='2026-11-23' AND created_at>=TIMESTAMP '2026-11-23 08:00:00' AND created_at<TIMESTAMP '2026-11-23 16:34:44' AND user_id IN ({ids}) AND (event_name LIKE 'heroclub_%') GROUP BY 1,2,3,4,5 ORDER BY 1,2,3"
}
batch(jobs)
