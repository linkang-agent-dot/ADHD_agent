# -*- coding: utf-8 -*-
"""取数小工具：run(name, sql) -> 写 sql/<name>.sql 与 data/<name>.json；行数撞上限即报截断。
用法: python q.py <name>  (从 sql/<name>.sql 读)；或在别的脚本 import q; q.run(name, sql)"""
import sys, os, json, time
sys.path.insert(0, r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
HERE = os.path.dirname(os.path.abspath(__file__))
CAP = 50000
def run(name, sql=None, cache=True):
    sp = os.path.join(HERE, 'sql', name + '.sql'); dp = os.path.join(HERE, 'data', name + '.json')
    if sql is None:
        sql = open(sp, encoding='utf-8').read()
    else:
        open(sp, 'w', encoding='utf-8').write(sql.strip() + '\n')
    if cache and os.path.exists(dp) and os.path.getmtime(dp) > os.path.getmtime(sp):
        return json.load(open(dp, encoding='utf-8'))['rows']
    t = time.time()
    rows = execute_sql(sql.strip().rstrip(';'), 'TRINO_HF') or []
    if len(rows) >= CAP:
        raise RuntimeError(f'{name}: 返回 {len(rows)} 行 = 上限，视为截断')
    json.dump({'name': name, 'ran_at': time.strftime('%Y-%m-%d %H:%M:%S'), 'secs': round(time.time()-t,1),
               'row_count': len(rows), 'rows': rows}, open(dp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
    print(f'[{name}] {len(rows)} rows {time.time()-t:.1f}s', file=sys.stderr)
    return rows
if __name__ == '__main__':
    rows = run(sys.argv[1], cache=False)
    for r in rows[:int(sys.argv[2]) if len(sys.argv) > 2 else 60]:
        print(json.dumps(r, ensure_ascii=False, default=str))
