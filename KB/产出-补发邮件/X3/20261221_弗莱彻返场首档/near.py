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

sql="""with b as (select user_id,server_id,created_at bought,pay_channel,pay_price,discount,event_id from v1090.ods_user_order where partition_date>='2026-12-15' and iap_id='19454' and pay_status=1) select asset_id,reason_id,reason_sub_id,change_type,change_count,count(*) cnt from v1090.ods_user_asset a join b on a.user_id=b.user_id where a.partition_date='2026-12-21' and a.created_at between bought - interval '3' second and bought + interval '3' second group by 1,2,3,4,5 order by 6 desc limit 20"""
a=query(sql)
if a is not None:
 Path("near.json").write_text(json.dumps(a,ensure_ascii=False),encoding="utf8")
 print(len(a))
 for row in a[:22]:print(*row.values())
