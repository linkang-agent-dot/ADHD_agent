# 通用取数：python q.py <name>  —— 读 sql/<name>.sql，结果落 data/<name>.json
import sys,json,time
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0,r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
P=Path(__file__).resolve().parent
def run(name):
    sql=(P/'sql'/(name+'.sql')).read_text(encoding='utf-8')
    t=time.time(); rows=execute_sql(sql,'TRINO_HF')
    if rows is None: raise SystemExit(name+': None returned')
    if len(rows)>=50000: raise SystemExit('Possible 50000-row truncation: '+name)
    (P/'data'/(name+'.json')).write_text(json.dumps(rows,ensure_ascii=False,indent=1,default=str),encoding='utf-8')
    print(name,len(rows),'rows',round(time.time()-t,1),'s',flush=True)
    return rows
if __name__=='__main__':
    for n in sys.argv[1:]:
        rows=run(n)
        for r in rows[:40]: print(r)
