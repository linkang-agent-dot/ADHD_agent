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
query("""select event_name,count(*) ctr,count(distinct user_id) users,max(created_at) latest from v1090.ods_pb_client_application_log where partition_date between '2026-12-20' and '2026-12-21' and event_name like 'Video_%' and lower(json_extract_scalar(json_attrs,'$.urlPath')) like '%video_xmas_fletcher_pack_decoration%' group by 1 order by 2 desc""")
