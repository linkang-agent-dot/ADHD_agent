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

import json,concurrent.futures as cf
from pathlib import Path
def desc(t):
 a=query('describe v1090.'+t)
 if a:print(t,' '.join(str(next(iter(r.values()))) for r in a))

sql="""select mail_id,receiver,mail_subject,mail_action_type,created_at from v1090.ods_ingame_mail where partition_date>='2026-12-20' and cast(receiver as varchar) in ('1687265','1719194','2404216','2669473','2818738') and regexp_like(concat(coalesce(cast(reward_list as varchar),''),coalesce(cast(attachment as varchar),''),coalesce(mail_subject,'')),'1700|弗莱彻|Fletcher|小红帽') order by created_at desc limit 30"""
a=query(sql)
if a is not None:
 Path("mail.json").write_text(json.dumps(a,ensure_ascii=False),encoding="utf8")
 print(len(a))
 for row in a[:22]:print(*row.values())
