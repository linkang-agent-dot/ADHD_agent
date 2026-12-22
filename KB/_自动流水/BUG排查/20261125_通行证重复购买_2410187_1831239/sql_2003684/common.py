from pathlib import Path
import datetime,json,os,sys,winreg
sys.stdout.reconfigure(encoding='utf-8')
ROOT=Path(__file__).parent
sys.path.insert(0,r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts')
if not os.getenv('DATAIN_API_KEY'):
 with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:os.environ['DATAIN_API_KEY']=winreg.QueryValueEx(k,'DATAIN_API_KEY')[0]
from _datain_api import execute_sql
def save(name,d):(ROOT/(name+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=1,default=str),encoding='utf-8')
def query(name,sql):
 assert sql.strip().upper().startswith(('SELECT','WITH','SHOW'))
 (ROOT/(name+'.sql')).write_text(sql,encoding='utf-8')
 try:
  rows=execute_sql(sql,'TRINO_HF');save(name,{'at':datetime.datetime.now().astimezone().isoformat(),'row_count':len(rows),'rows':rows});print(name,'rows',len(rows),flush=True);return rows
 except Exception as e:
  err=type(e).__name__+': '+str(e);k=os.getenv('DATAIN_API_KEY','')
  if k:err=err.replace(k,'[REDACTED]')
  save(name,{'error':err});print(name,'ERROR',err[:400],flush=True);return None
if __name__=='__main__':
 name=sys.argv[1];sql=Path(sys.argv[2]).read_text(encoding='utf-8') if len(sys.argv)>2 else (ROOT/(name+'.sql')).read_text(encoding='utf-8')
 rows=query(name,sql)
 if rows is not None:
  for r in rows[:int(os.getenv('SHOWN','60'))]:print(json.dumps(r,ensure_ascii=False,default=str))
