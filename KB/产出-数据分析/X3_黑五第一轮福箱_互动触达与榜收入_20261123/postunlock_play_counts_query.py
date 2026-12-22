import sys,json
from query import ROOT,batch
sys.stdout.reconfigure(encoding='utf-8')
jobs={}
for lab,skin,date in [('bf','104703','2026-11-23'),('hw','104203','2026-10-26')]:
    opens=json.loads((ROOT/(lab+'_opens.json')).read_text(encoding='utf-8'))
    ids=','.join("'"+r['user_id']+"'" for r in opens if r['opens']>=2500)
    jobs[lab+'_postunlock_play_events']=f"""SELECT user_id,created_at,json_extract_scalar(json_attrs,'$.urlPath') path
    FROM iceberg.v1090.ods_pb_client_application_log
    WHERE partition_date='{date}' AND created_at>=TIMESTAMP '{date} 08:00:00'
      AND created_at<TIMESTAMP '{date} 16:00:00' AND user_id IN ({ids})
      AND event_name='Video_PlaySuccess'
      AND json_extract_scalar(json_attrs,'$.urlPath') LIKE '%HeroClubVideo/%{skin}_interact_%'
    ORDER BY user_id,created_at"""
batch(jobs)
