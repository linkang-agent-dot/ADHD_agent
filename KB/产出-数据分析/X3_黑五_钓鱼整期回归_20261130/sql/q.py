# usage: python q.py name  -> runs name.sql, writes name.json (data list); warns on truncation
import sys,subprocess,json,os
name=sys.argv[1]; lim=sys.argv[2] if len(sys.argv)>2 else '20000'
sql=open(name+'.sql',encoding='utf-8').read()
p=subprocess.run([sys.executable,'C:/ADHD_agent/.agents/skills/ai-to-sql/scripts/query_trino.py','--datasource','TRINO_HF','--limit',lim,'--sql',sql],capture_output=True)
out=p.stdout.decode('utf-8',errors='replace')
try: res=json.loads(out)
except Exception: print(out[:3000]); print(p.stderr.decode('utf-8','replace')[:2000]); sys.exit(1)
if 'error' in res: print('ERROR',res['error'][:3000]); sys.exit(1)
data=res['data']
json.dump(data,open(name+'.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
print(name,'rows',len(data),'TRUNCATED?' if len(data)>=int(lim) else '')
for r in data[:int(sys.argv[3]) if len(sys.argv)>3 else 40]: print(r)
