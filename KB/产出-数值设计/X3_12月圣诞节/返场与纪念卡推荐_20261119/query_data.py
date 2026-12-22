"""Run saved read-only Datain queries, preserving result/error and timestamp."""
import concurrent.futures
import datetime as dt
import json
from pathlib import Path
import sys
sys.path.insert(0,r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
ROOT=Path(__file__).resolve().parent/'evidence'

def run(name,sql):
    (ROOT/(name+'.sql')).write_text(sql,encoding='utf-8')
    try:
        rows=execute_sql(sql,'TRINO_HF')
        result={'checked_utc':dt.datetime.now(dt.UTC).isoformat(),'datasource':'TRINO_HF','row_count':len(rows),'data':rows,'error':None}
    except Exception as e:
        result={'checked_utc':dt.datetime.now(dt.UTC).isoformat(),'error':str(e)}
    (ROOT/(name+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
    print(name+': '+str(result.get('row_count',result.get('error'))),flush=True)
    return result

if __name__=='__main__':
    if sys.argv[1]=='schema':
        names=['ods_user_order','ods_user_asset','ods_user_activity','ods_user_hero','dl_active_user_asset_balance_d','ods_user_daily']
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
            list(pool.map(lambda n:run('schema_'+n,'SHOW COLUMNS FROM iceberg.v1090.'+n),names))
    else:
        for name in sys.argv[1:]:run(name,(ROOT/(name+'.sql')).read_text(encoding='utf-8'))
