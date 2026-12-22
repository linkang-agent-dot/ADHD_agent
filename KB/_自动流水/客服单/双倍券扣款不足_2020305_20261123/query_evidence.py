from pathlib import Path
import sys,json,os,winreg,datetime
ROOT=Path(__file__).parent
sys.path.insert(0,r'C:/ADHD_agent/.agents/skills/ai-to-sql/scripts')
from _datain_api import execute_sql
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:os.environ['DATAIN_API_KEY']=winreg.QueryValueEx(k,'DATAIN_API_KEY')[0]
def run(name,sql):
    assert sql.lstrip().upper().startswith(('SELECT','DESCRIBE','SHOW'))
    (ROOT/(name+'.sql')).write_text(sql,encoding='utf-8')
    rows=execute_sql(sql,'TRINO_HF')
    result={'queried_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'datasource':'TRINO_HF','sql':sql,'rows':rows}
    (ROOT/(name+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
    print(name,'ROWS',len(rows));print(json.dumps(rows[:12],ensure_ascii=False,default=str)[:4500]);return rows
