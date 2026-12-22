import json,sys
from query import ROOT,batch
sys.stdout.reconfigure(encoding='utf-8')
rs=json.loads((ROOT/'rank_reach_summary.json').read_text(encoding='utf-8'))['rows'];ids=','.join("'"+r['user_id']+"'" for r in rs)
batch({
 'bf_all42_activity_login_dlc':f"SELECT user_id,platform,attribute4 patch_ver,count(*) n,min(created_at) first_t,max(created_at) last_t FROM iceberg.v1090.ods_user_login WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-23' AND created_at>=TIMESTAMP '2026-11-13 08:00:00' AND created_at<TIMESTAMP '2026-11-23 08:00:00' AND user_id IN ({ids}) GROUP BY 1,2,3 ORDER BY 1,first_t",
 'bf_qte_functional_versions':"SELECT json_extract_scalar(json_attrs,'$.res_version') res_version,count(*) n,count(distinct user_id) users,min(created_at) first_t,max(created_at) last_t FROM iceberg.v1090.ods_pb_client_application_log WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-23' AND created_at>=TIMESTAMP '2026-11-13 08:00:00' AND created_at<TIMESTAMP '2026-11-23 08:00:00' AND event_name='Video_PlaySuccess' AND json_extract_scalar(json_attrs,'$.urlPath') LIKE '%RoleF1047_104703_interact_intimate_qte%' GROUP BY 1 ORDER BY 1"
})
