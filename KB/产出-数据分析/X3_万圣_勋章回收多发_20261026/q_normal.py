import sys; sys.path.insert(0, r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
rec = execute_sql("""SELECT user_id, sum(change_count) m, min(created_at) t FROM v1090.ods_user_asset WHERE asset_id='Item_1235'
 AND reason_id='item_op_activity_close_item_recycle' AND partition_date>='2026-10-26' GROUP BY 1""", 'TRINO_HF')
cl = execute_sql("""SELECT user_id, change_count c, created_at t FROM v1090.ods_user_asset WHERE asset_id='Item_1002'
 AND reason_id='item_op_activity_close_item_recycle_replace' AND partition_date>='2026-10-26'""", 'TRINO_HF')
claims = {}
for r in cl: claims.setdefault(r['user_id'], []).append(int(r['c']))
n100 = n25 = nun = 0; m100 = m25 = mun = 0; t25 = []
for r in rec:
    m = int(r['m']); cs = claims.get(r['user_id'], [])
    if m * 100 in cs: n100 += 1; m100 += m
    elif m * 25 in cs: n25 += 1; m25 += m; t25.append(r['t'])
    else: nun += 1; mun += m
print('勋章回收总人数', len(rec), '最新回收时间', max(r['t'] for r in rec))
print('按100钻领了补钻(要扣):', n100, '人', m100, '个')
print('按25钻领了补钻(正常回收, 不用扣):', n25, '人', m25, '个', '最早', min(t25) if t25 else None)
print('已回收未领补钻:', nun, '人', mun, '个')
r100 = [r for r in rec]
print('回收时间 >= 热更后(估) 的人数 by hour:')
import collections
c = collections.Counter(r['t'][:13] for r in rec); print(sorted(c.items())[-8:])
