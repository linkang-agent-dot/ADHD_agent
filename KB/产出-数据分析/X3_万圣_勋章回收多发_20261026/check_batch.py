# -*- coding: utf-8 -*-
"""合并前核对某个扣回批次 MR 的新增行（只读）。用法：python check_batch.py <diff文件> <批次号>
查：批次号/行ID唯一/同人不重复/服务器对得上/本人确实按100钻领了/累计扣≤勋章×75/本批值≤当前余额(否则会挂欠账)/再扣的人上一批已落地"""
import sys, io, re, csv, collections
sys.path.insert(0, r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
diff, VER = sys.argv[1], sys.argv[2]
rows = []
for l in io.open(diff, encoding='utf-8'):
    if l.startswith('+'):
        f = l[1:].rstrip('\n').split('\t')
        rows.append((f[0], f[1], f[2], int(re.search(r'""Val"":(\d+)', f[3]).group(1)), f[4].strip()))
bad = collections.defaultdict(list)
if any(r[4] != VER for r in rows): bad['批次号不对'] = [r for r in rows if r[4] != VER]
ids = collections.Counter(r[0] for r in rows); bad['行ID重复'] = [k for k, v in ids.items() if v > 1]
us = collections.Counter(r[1] for r in rows); bad['同人多行'] = [k for k, v in us.items() if v > 1]
led = list(csv.DictReader(io.open('扣除台账.csv', encoding='utf-8-sig')))
prev = collections.Counter(); 
for r in led:
    if r['VersionID'] != VER: prev[r['玩家UID']] += int(r['扣钻'])
inl = ','.join("'%s'" % r[1] for r in rows)
rec = {r['user_id']: (int(r['m']), r['sid']) for r in execute_sql(f"""SELECT user_id, max(server_id) sid, sum(change_count) m FROM v1090.ods_user_asset
  WHERE asset_id='Item_1235' AND reason_id='item_op_activity_close_item_recycle' AND partition_date>='2026-10-26' AND user_id IN ({inl}) GROUP BY 1""", 'TRINO_HF')}
cl = collections.defaultdict(list)
for r in execute_sql(f"""SELECT user_id, change_count c FROM v1090.ods_user_asset WHERE asset_id='Item_1002' AND reason_id='item_op_activity_close_item_recycle_replace'
  AND partition_date>='2026-10-26' AND user_id IN ({inl})""", 'TRINO_HF'): cl[r['user_id']].append(int(r['c']))
bal = {r['user_id']: (int(r['balance']), r['created_at']) for r in execute_sql(f"""WITH x AS (SELECT user_id, balance, created_at, row_number() OVER (PARTITION BY user_id ORDER BY created_at DESC) rn
  FROM v1090.ods_user_asset WHERE partition_date>='2026-10-26' AND asset_id='Item_1002' AND user_id IN ({inl}) AND balance IS NOT NULL) SELECT user_id, balance, created_at FROM x WHERE rn=1""", 'TRINO_HF')}
got = {r['user_id']: int(r['n']) for r in execute_sql(f"""SELECT user_id, sum(change_count) n FROM v1090.ods_user_asset WHERE partition_date>='2026-10-26'
  AND created_at>=timestamp '2026-10-26 18:00:00' AND asset_id='Item_1002' AND reason_id IN ('cfg:apply:recycle','cfg:cap:recycle') AND user_id IN ({inl}) GROUP BY 1""", 'TRINO_HF')}
capseen = {r['user_id'] for r in execute_sql(f"""SELECT DISTINCT user_id FROM v1090.ods_user_asset WHERE partition_date>='2026-10-27'
  AND created_at>=timestamp '2026-10-27 11:45:00' AND asset_id='Item_1002' AND reason_id='cfg:cap:recycle' AND user_id IN ({inl})""", 'TRINO_HF')}
FULL = '--full' in sys.argv   # 封顶模式批次：Val 写全额还欠，执行时服务端封顶 ⇒ 不查「本批值>余额」
last = execute_sql("SELECT max(created_at) t FROM v1090.ods_user_asset WHERE partition_date>='2026-10-26' AND asset_id='Item_1002'", 'TRINO_HF')[0]['t']
over_bal = []
for rid, u, sid, v, ver in rows:
    m, rsid = rec.get(u, (0, ''))
    if not m: bad['没有勋章回收记录'].append(u); continue
    if rsid != sid: bad['服务器对不上'].append((u, sid, rsid))
    if m * 100 not in cl.get(u, []): bad['没按100钻领补钻'].append(u)
    done = got.get(u, 0) if u in capseen else prev[u]   # 热更后登录过的：已扣以实扣为准（封顶批次实扣<出表值是正常的）
    if done + v > m * 75: bad['累计扣超过勋章×75(扣多)'].append((u, done, v, m * 75))
    if u not in capseen and prev[u] and got.get(u, 0) < prev[u]: bad['上一批还没落地就再扣'].append((u, prev[u], got.get(u, 0)))
    b = bal.get(u, (None, ''))[0]
    if b is None: bad['拿不到当前余额'].append(u)
    elif v > b and not FULL: over_bal.append((u, v, b))
print('数仓截至', last, '| 新增行', len(rows), '人', len(us), '合计', sum(r[3] for r in rows), '钻 | 其中再扣(上一批已扣满)', sum(1 for r in rows if prev[r[1]]))
for k, v in bad.items():
    print(('❌ ' if v else '✅ ') + k, len(v), v[:5])
print('⚠️ 本批值 > 当前余额（合了会挂欠账）', len(over_bal), '人，超出合计', sum(v - b for _, v, b in over_bal), over_bal[:8])
