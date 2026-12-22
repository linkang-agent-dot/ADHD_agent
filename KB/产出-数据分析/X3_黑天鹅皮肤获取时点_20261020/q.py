# 用法: python q.py sql/xxx.sql  -> 打印 TSV 并存 raw/xxx.json
import sys, os, json, subprocess
here = os.path.dirname(os.path.abspath(__file__))
p = sys.argv[1]; sql = open(os.path.join(here, p), encoding='utf-8').read()
r = subprocess.run([sys.executable, r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts\query_trino.py',
    '--datasource', 'TRINO_HF', '--limit', '20000', '--sql', sql], capture_output=True, text=True, encoding='utf-8', env={**os.environ,'PYTHONIOENCODING':'utf-8'})
d = json.loads(r.stdout)
if 'error' in d: print('ERR', d['error'][:2000]); sys.exit(1)
name = os.path.splitext(os.path.basename(p))[0]
json.dump(d, open(os.path.join(here, 'raw', name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
cols = d['columns']; print('\t'.join(cols))
for row in d['data']: print('\t'.join(str(row.get(c)) for c in cols))
print('# rows', d['row_count'], '(limit 20000)')
