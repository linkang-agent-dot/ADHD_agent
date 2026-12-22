import json,sys
from query import ROOT,batch
sys.stdout.reconfigure(encoding='utf-8')
assets=json.loads((ROOT/'hw_rank_skin_unlocks.json').read_text(encoding='utf-8'))
owners=sorted({r['user_id'] for r in assets if r['asset_id']=='HeroSkin_104203' and r['change_type']=='1' and r['created_at']<'2026-10-26 16:00:00'})
assert len(owners)==20
ids=','.join("'"+u+"'" for u in owners)
win="partition_date BETWEEN '2026-10-26' AND '2026-11-23' AND created_at>=TIMESTAMP '2026-10-26 08:00:00' AND created_at<TIMESTAMP '2026-11-23 08:00:00'"
path="json_extract_scalar(json_attrs,'$.urlPath')"
filt=f"{win} AND user_id IN ({ids}) AND event_name LIKE 'Video_%' AND {path} LIKE '%HeroClubVideo/%104203_interact_%'"
batch({
 'hw_long_video_events':f"SELECT user_id,created_at,event_name,{path} path,json_extract_scalar(json_attrs,'$.res_version') res_version FROM iceberg.v1090.ods_pb_client_application_log WHERE {filt} ORDER BY user_id,created_at",
 'hw_long_video_count':f"SELECT event_name,count(*) n,count(distinct user_id) users,min(created_at) first_t,max(created_at) last_t FROM iceberg.v1090.ods_pb_client_application_log WHERE {filt} GROUP BY 1 ORDER BY 1",
 'hw_long_login_activity':f"SELECT user_id,date_format(created_at-INTERVAL '8' HOUR,'%Y-%m-%d') activity_day,count(*) logins,min(created_at) first_t,max(created_at) last_t FROM iceberg.v1090.ods_user_login WHERE {win} AND user_id IN ({ids}) GROUP BY 1,2 ORDER BY 1,2"
})
