import json,os,sys,winreg
from pathlib import Path
HERE=Path(__file__).resolve().parent
if not os.environ.get('DATAIN_API_KEY'):
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:os.environ['DATAIN_API_KEY']=winreg.QueryValueEx(k,'DATAIN_API_KEY')[0]
sys.path.insert(0,r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts')
from get_game_info import get_game_info
from query_trino import execute_sql
info=get_game_info();(HERE/'datain_permissions.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf-8')
print('permissions',info['full_access'],'game_cds',info['game_cds'],flush=True)
out={}
for t in ['ods_user_order','ods_user_asset','ods_user_activity']:
    sql=f'SELECT * FROM iceberg.v1090.{t} LIMIT 1'
    try:
        d=execute_sql(sql,1,'TRINO_HF');out[t]={'sql':sql,'columns':d['columns'],'row_count':d['row_count']};print(t,d['columns'],flush=True)
    except Exception as e:out[t]={'sql':sql,'error':str(e)};print(t,'ERROR',str(e),flush=True)
(HERE/'datain_metadata.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
