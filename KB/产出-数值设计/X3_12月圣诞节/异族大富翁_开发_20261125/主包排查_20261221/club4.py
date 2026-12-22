import os,winreg
os.environ['DATAIN_API_KEY']=winreg.QueryValueEx(winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment'),'DATAIN_API_KEY')[0]
import sys,contextlib,io
sys.path.insert(0,'C:/ADHD_agent/skills/ai-to-sql/scripts')
def query(q):
 try:
  with contextlib.redirect_stderr(io.StringIO()),contextlib.redirect_stdout(io.StringIO()):
   from _datain_api import execute_sql
   a=execute_sql(q,'TRINO_HF')
  for row in a:print(*row.values())
  print('rows',len(a))
 except Exception as e:
  import re
  print(type(e).__name__,re.sub(r'https?://\S+|[a-zA-Z0-9_+.=-]{22,}', '***', str(e))[:160])
src=""" from v1090.ods_pb_client_application_log where partition_date between '2026-12-18' and '2026-12-21' and event_name in ('Video_PlaySuccess','Video_PlaybackFailed','Video_OpenMediaFailed','Video_DecoderDowngrade','Video_PlayRecovered','Video_PlaybackStalled') """
query("""with a as (select user_id,created_at,app_version,event_name,lower(json_extract_scalar(json_attrs,'$.urlPath')) u,json_extract_scalar(json_attrs,'$.isRemote') rem,json_extract_scalar(json_attrs,'$.decoderMode') dec, lower(json_extract_scalar(json_attrs,'$.error')) err """+src+""" and regexp_like(lower(json_attrs),'rolef1030_|103005|fletcher_skin05')) select regexp_extract(u,'(rolef1030_[0-9]+|fletcher_skin05)',1) skin,case when u like '%interact%' then 'cg' else 'base' end kind, event_name,case when event_name='Video_PlaybackFailed' then regexp_replace(regexp_replace(substr(err,1,80),'https?[^ ]+','***'),'[a-z0-9_./=-]{20,}','***') end cause,count(*) cnt,count(distinct user_id) users,max(created_at) latest from a where regexp_like(u,'rolef1030_|103005|fletcher_skin05') group by 1,2,3,4 order by 1,2,3 limit 40""")
