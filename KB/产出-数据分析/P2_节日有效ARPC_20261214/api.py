from pathlib import Path as P
import sys,json,collections,datetime as dt
sys.path.insert(0,r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
def q(name,sql):
 p=P(name+'.json')
 if not p.exists():
  P(name+'.sql').write_text(sql,encoding='utf8')
  a=execute_sql(sql,'TRINO_AWS')
  assert a and len(a)<50000
  p.write_text(json.dumps(a,default=str),encoding='utf8')
 return json.loads(p.read_text())
if __name__=='__main__':
 a=q('sample',"""select reason_id,asset_id,count(*) n from v1041.ods_user_asset where partition_date='2026-11-24' and change_type='2' group by 1,2 having count(*)>300 order by 3 desc""")
 print(len(a),a[:3])
