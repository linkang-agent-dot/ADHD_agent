# 用法: python q.py sql/xxx.sql  -> 打印 TSV 并存 raw/xxx.json（进程内调用，避免长 SQL 超命令行长度）
import sys, os, json
sys.path.insert(0, r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts')
from query_trino import execute_sql
here = os.path.dirname(os.path.abspath(__file__))
p = sys.argv[1]; sql = open(os.path.join(here, p), encoding='utf-8').read()
try: d = execute_sql(sql, limit=20000, datasource='TRINO_HF')
except Exception as e: print('ERR', str(e)[:2000]); sys.exit(1)
name = os.path.splitext(os.path.basename(p))[0]
json.dump(d, open(os.path.join(here, 'raw', name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
cols = d['columns']; print('\t'.join(cols))
for row in d['data']: print('\t'.join(str(row.get(c)) for c in cols))
print('# rows', d['row_count'], '(limit 20000)')
