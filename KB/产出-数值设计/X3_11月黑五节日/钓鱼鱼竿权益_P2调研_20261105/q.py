# 跑 P2 数仓 SQL，打印成 TSV，并存 json：python q.py <name> <sqlfile|sql> [datasource]
import sys, json, subprocess, os
name, sql = sys.argv[1], sys.argv[2]
ds = sys.argv[3] if len(sys.argv) > 3 else 'TRINO_AWS'
if os.path.exists(sql): sql = open(sql, encoding='utf-8').read()
r = subprocess.run([sys.executable, '-X', 'utf8', r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts\query_trino.py', '--datasource', ds, '--limit', '20000', '--sql', sql], capture_output=True, env={**os.environ, 'PYTHONIOENCODING': 'utf-8'})
out = r.stdout.decode('utf-8', 'replace')
try:
    j = json.loads(out[out.index('{'):])
except Exception:
    print(out[-3000:], r.stderr.decode('utf-8', 'replace')[-2000:]); sys.exit(1)
json.dump(j, open(f'{name}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
cols = j['columns']; print('\t'.join(cols))
for row in j['data']: print('\t'.join(str(row.get(c)) for c in cols))
print('rows', len(j['data']))
