# 跑 SQL 落 JSON：python run.py q1_dau  （读 q1_dau.sql 写 q1_dau.json），行数==limit 视为截断报错
import sys, json, subprocess, io, os
here=os.path.dirname(os.path.abspath(__file__))
Q=r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts\query_trino.py'
for name in sys.argv[1:]:
    sql=io.open(os.path.join(here,name+'.sql'),encoding='utf-8').read()
    sql='\n'.join(l for l in sql.splitlines() if not l.strip().startswith('--'))
    lim=50000
    r=subprocess.run([sys.executable,Q,'--datasource','TRINO_HF','--limit',str(lim),'--sql',sql],capture_output=True,text=True,encoding='utf-8',env=dict(os.environ,PYTHONIOENCODING='utf-8'))
    t=r.stdout
    try:
        d=json.loads(t[t.index('{'):])
    except Exception:
        print(name,'FAIL',t[-2000:],r.stderr[-2000:]); continue
    if 'data' not in d: print(name,'FAIL',str(d)[:2000]); continue
    n=len(d['data'])
    if n>=lim: print(name,'TRUNCATED',n); continue
    json.dump(d['data'],io.open(os.path.join(here,name+'.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=0)
    print(name,'rows',n)
