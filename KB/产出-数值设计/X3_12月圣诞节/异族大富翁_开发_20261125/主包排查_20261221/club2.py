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
query("""with a as (select user_id,created_at,app_version,event_name,lower(json_extract_scalar(json_attrs,'$.urlPath')) u,json_extract_scalar(json_attrs,'$.isRemote') rem,json_extract_scalar(json_attrs,'$.decoderMode') dec """+src+""" and (lower(json_attrs) like '%103005%' or lower(json_attrs) like '%rolef1030%' or lower(json_attrs) like '%fletcher%')) select case when u like '%103005%' then regexp_extract(u,'103005_([a-z_]+)_sbs',1) else 'others' end clip,case when u like '%103005%' then '05' else 'other' end skin,rem,dec,app_version,event_name,count(*),count(distinct user_id) users,min(created_at) t0,max(created_at) t1 from a where u like '%103005%' or event_name='Video_PlaybackFailed' group by 1,2,3,4,5,6 order by 2,1 limit 30""")
