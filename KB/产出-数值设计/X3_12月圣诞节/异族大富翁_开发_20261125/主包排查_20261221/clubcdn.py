import os,winreg
os.environ['DATAIN_API_KEY']=winreg.QueryValueEx(winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment'),'DATAIN_API_KEY')[0]
import sys,contextlib,io
sys.path.insert(0,'C:/ADHD_agent/skills/ai-to-sql/scripts')
def query(q):
 try:
  with contextlib.redirect_stderr(io.StringIO()),contextlib.redirect_stdout(io.StringIO()):
   from _datain_api import execute_sql
   a=execute_sql(q,'TRINO_HF')
  return a
  print('rows',len(a))
 except Exception as e:
  import re
  print(type(e).__name__,re.sub(r'https?://\S+|[a-zA-Z0-9_+.=-]{22,}', '***', str(e))[:160])
src=""" from v1090.ods_pb_client_application_log where partition_date between '2026-12-18' and '2026-12-21' and event_name in ('Video_PlaySuccess','Video_PlaybackFailed','Video_OpenMediaFailed','Video_DecoderDowngrade','Video_PlayRecovered','Video_PlaybackStalled') """
import requests,urllib.parse as up,re
rows=query("""select distinct json_extract_scalar(json_attrs,'$.resolvedUrl') r from v1090.ods_pb_client_application_log where partition_date='2026-12-21' and event_name='Video_PlaybackFailed' and lower(json_attrs) like '%rolef1030_103004_interact%' """)
for row in rows:
 u=up.urlsplit(row['r'])
 assert u.hostname=='24f6c3103e1090x3.cdn.a3games.com' and u.scheme in ['https','http']
 m=re.search('RoleF1030_103004_interact_(drink|intimate|whisper)_sbs.mp4',u.path,re.I)
 if not m:print('no match');continue
 clip=m.group(1)
 for id,path in [(103004,u.path),(103001,re.sub('103004/RoleF1030_103004_interact_.*.mp4','103001/video_heroclub_fletcher_103001_interact_'+clip+'.mp4',u.path,flags=re.I))]:
  try:
   resp=requests.get('https://'+u.hostname+path,headers={'Range':'bytes=0-31'},stream=True,timeout=6,allow_redirects=False)
   print(id,clip,resp.status_code,resp.headers.get('Content-Type'),b'ftyp' in next(resp.iter_content(32),b''))
   resp.close()
  except Exception as e:print(type(e).__name__)

