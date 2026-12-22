import json,sys
from query import ROOT,batch
sys.stdout.reconfigure(encoding='utf-8')
rows=json.loads((ROOT/'rank_interact_unlock_summary.json').read_text(encoding='utf-8'))['rows']
vid=json.loads((ROOT/'bf_owner_video_dlc.json').read_text(encoding='utf-8'))
played={r['user_id'] for r in vid if r['event_name']=='Video_PlaySuccess' and r['path'] and '_104703_interact_' in r['path'] and 'HeroClubVideo/' in r['path']}
miss=[r for r in rows if r['supreme_skin_confirmed'] and r['user_id'] not in played]
ids=','.join("'"+r['user_id']+"'" for r in miss)
hwassets=json.loads((ROOT/'hw_rank_skin_unlocks.json').read_text(encoding='utf-8'))
hwids=','.join("'"+u+"'" for u in sorted({r['user_id'] for r in hwassets if r['asset_id']=='HeroSkin_104203' and r['change_type']=='1'}))
cte=f"""WITH t AS (SELECT user_id,created_at,json_extract_scalar(json_attrs,'$.text') txt FROM iceberg.v1090.ods_pb_user_event WHERE partition_date='2026-11-23' AND created_at>=TIMESTAMP '2026-11-23 08:00:00' AND created_at<TIMESTAMP '2026-11-23 16:34:44' AND user_id IN ({ids}) AND event_name='ui_tape' AND json_attrs LIKE '%UIHeroClub%'), l AS (SELECT user_id,created_at,line,split(line,chr(9)) f FROM t CROSS JOIN UNNEST(split(txt,chr(10))) AS u(line)) """
batch({
 'bf_missing_club_paths':cte+"SELECT user_id,element_at(f,2) typ,element_at(f,4) path,count(*) n,min(created_at) first_t,max(created_at) last_t,min(line) example FROM l WHERE cardinality(f)>=4 AND element_at(f,3)='UIHeroClub' AND element_at(f,2) IN ('C','D','R','G') GROUP BY 1,2,3 ORDER BY 1,n DESC",
 'bf_4023_positive_control':"SELECT json_extract_scalar(json_attrs,'$.urlPath') path,count(*) n,count(distinct user_id) users,min(created_at) first_t,max(created_at) last_t FROM iceberg.v1090.ods_pb_client_application_log WHERE partition_date BETWEEN '2026-11-20' AND '2026-11-23' AND event_name='Video_PlaySuccess' AND json_extract_scalar(json_attrs,'$.res_version')='4023' AND json_attrs LIKE '%104703_interact_%' GROUP BY 1",
 'hw_owner_login_dlc':f"SELECT user_id,created_at,platform,app_version,attribute4 patch_ver,to_hex(sha256(to_utf8(coalesce(device_id,'')))) device_hash FROM iceberg.v1090.ods_user_login WHERE partition_date BETWEEN '2026-10-25' AND '2026-10-26' AND created_at<TIMESTAMP '2026-10-26 16:34:44' AND user_id IN ({hwids}) ORDER BY user_id,created_at",
 'hw_owner_video_dlc':f"SELECT user_id,event_name,json_extract_scalar(json_attrs,'$.urlPath') path,json_extract_scalar(json_attrs,'$.res_version') res_version,count(*) n,min(created_at) first_t,max(created_at) last_t,min(json_attrs) attrs FROM iceberg.v1090.ods_pb_client_application_log WHERE partition_date='2026-10-26' AND created_at>=TIMESTAMP '2026-10-26 08:00:00' AND created_at<TIMESTAMP '2026-10-26 16:34:44' AND user_id IN ({hwids}) AND event_name LIKE 'Video_%' GROUP BY 1,2,3,4 ORDER BY 1,2,3"
})
