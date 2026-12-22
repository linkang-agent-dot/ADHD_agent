import sys, io, time
sys.path.insert(0, r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts')
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from query_trino import execute_sql
sql = open(sys.argv[1], encoding='utf-8').read()
ds = sys.argv[2] if len(sys.argv)>2 else 'TRINO_HF'
t=time.time()
r = execute_sql(sql, limit=20000, datasource=ds)
cols = r.get('columns'); data = r.get('data', [])
if cols is None: print(r); sys.exit()
out = sys.argv[3] if len(sys.argv)>3 else None
lines=['\t'.join(cols)]+['\t'.join(str(d.get(c)) for c in cols) for d in data]
if out: open(out,'w',encoding='utf-8').write('\n'.join(lines))
print('\n'.join(lines[:300]))
print('# rows', len(data), 'sec', round(time.time()-t))
