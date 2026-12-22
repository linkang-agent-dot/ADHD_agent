"""只读Datain取数，SQL与原始结果逐项保存，显式HF与行数上限。"""
from pathlib import Path
import sys,os,json,datetime,winreg
ROOT=Path(__file__).resolve().parents[1]
if not os.environ.get('DATAIN_API_KEY'):
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as key:
        os.environ['DATAIN_API_KEY']=winreg.QueryValueEx(key,'DATAIN_API_KEY')[0]
sys.path.insert(0,r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts')
from query_trino import execute_sql

def query(name):
    sql=(ROOT/'sql'/(name+'.sql')).read_text('utf-8')
    started=datetime.datetime.now(datetime.timezone.utc).isoformat()
    try:
        r=execute_sql(sql,datasource='TRINO_HF',limit=20000)
        r['audit']={'started_utc':started,'datasource':'TRINO_HF','limit':20000}
        (ROOT/'evidence'/(name+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
        assert r['row_count']<20000,'possible local truncation'
        print(name,'rows',r['row_count'],flush=True)
        for row in r['data'][:65]:print(json.dumps(row,ensure_ascii=False),flush=True)
        return r
    except Exception as e:
        (ROOT/'evidence'/(name+'_error.json')).write_text(json.dumps({'at':started,'error':str(e)},ensure_ascii=False,indent=2),encoding='utf-8')
        raise

if __name__=='__main__':query(sys.argv[1])
