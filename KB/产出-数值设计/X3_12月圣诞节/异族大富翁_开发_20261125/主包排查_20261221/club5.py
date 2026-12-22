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
query("""with a as (select user_id,created_at,event_name,lower(json_extract_scalar(json_attrs,'$.urlPath')) u,json_extract_scalar(json_attrs,'$.isRemote') rem,json_extract_scalar(json_attrs,'$.decoderMode') dec,json_extract_scalar(json_attrs,'$.resolvedUrl') r from v1090.ods_pb_client_application_log where partition_date='2026-12-21' and event_name in ('Video_PlaySuccess','Video_PlaybackFailed','Video_OpenMediaFailed','Video_DecoderDowngrade','Video_PlayRecovered','Video_PlaybackStalled') and created_at>=timestamp '2026-12-21 08:00:00'), b as (select distinct user_id from a where u like '%rolef1030_103004_interact%' and event_name='Video_PlaybackFailed') select case when u like '%rolef1030%' then regexp_extract(u,'rolef1030_([a-z0-9_]+)[.]mp4',1) else 'other' end vid,rem,dec,event_name,case when u like '%rolef1030_103004_interact%' then url_extract_host(r) end host,count(*) cnt,min(created_at) t0,max(created_at) t1 from a join b using(user_id) group by 1,2,3,4,5 order by 7 limit 30""")
