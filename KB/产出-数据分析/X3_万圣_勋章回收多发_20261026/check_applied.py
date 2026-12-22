# -*- coding: utf-8 -*-
"""热更后核对：批次实扣（reason cfg:apply:recycle）vs 台账 Val；找扣多/扣成欠账/未入账。用法：python check_applied.py"""
import csv, io, sys, collections
sys.path.insert(0, r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
led = list(csv.DictReader(io.open('扣除台账.csv', encoding='utf-8-sig')))
billed = collections.Counter()
for r in led: billed[r['玩家UID']] += int(r['扣钻'])
inl = ','.join("'%s'" % u for u in billed)
got = {g['user_id']: (int(g['n']), g['t0'], g['t1']) for g in execute_sql(f"""SELECT user_id, sum(change_count) n, min(created_at) t0, max(created_at) t1
  FROM v1090.ods_user_asset WHERE partition_date>='2026-10-26' AND created_at>=timestamp '2026-10-26 18:00:00' AND asset_id='Item_1002'
  AND reason_id IN ('cfg:apply:recycle','cfg:cap:recycle') AND user_id IN ({inl}) GROUP BY 1""", 'TRINO_HF')}
last = execute_sql("SELECT max(created_at) t FROM v1090.ods_user_asset WHERE partition_date>='2026-10-26' AND asset_id='Item_1002'", 'TRINO_HF')[0]['t']
over = [(u, got[u][0], billed[u]) for u in got if got[u][0] > billed[u]]
short = [(u, got[u][0], billed[u]) for u in got if got[u][0] < billed[u]]
print('数仓最新流水', last)
print('已入账', len(got), '/', len(billed), '人；实扣合计', sum(v[0] for v in got.values()), '/ 应扣', sum(billed.values()))
print('首条/末条', min((v[1] for v in got.values()), default=None), max((v[2] for v in got.values()), default=None))
print('实扣>应扣(扣多)', len(over), over[:10])
print('实扣<应扣(余额不够→挂了欠账)', len(short), sum(b - g for _, g, b in short), short[:10])
