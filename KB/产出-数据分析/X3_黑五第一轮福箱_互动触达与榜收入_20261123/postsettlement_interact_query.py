import sys,json
from query import ROOT,batch
sys.stdout.reconfigure(encoding='utf-8')
jobs={}
for label,a,b,hero,skin in [('bf','2026-11-23 08:00:00','2026-11-23 16:34:44','1047','104703'),('hw','2026-10-26 08:00:00','2026-10-26 16:34:44','1042','104203')]:
    opens=json.loads((ROOT/(label+'_opens.json')).read_text(encoding='utf-8'))
    ids=','.join("'"+r['user_id']+"'" for r in opens if r['opens']>=2500)
    jobs[label+'_postsettlement_videos']=f"""SELECT user_id,event_name,json_extract_scalar(json_attrs,'$.urlPath') path,count(*) n,min(created_at) first_t,max(created_at) last_t FROM iceberg.v1090.ods_pb_client_application_log WHERE partition_date='{a[:10]}' AND created_at>=TIMESTAMP '{a}' AND created_at<TIMESTAMP '{b}' AND user_id IN ({ids}) AND json_attrs LIKE '%{skin}%' AND event_name LIKE 'Video_%' GROUP BY 1,2,3 ORDER BY 1,2,3"""
batch(jobs)
