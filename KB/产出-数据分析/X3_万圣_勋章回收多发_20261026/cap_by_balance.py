# -*- coding: utf-8 -*-
"""扣除额封顶 = min(勋章数×75, 玩家当前钻石余额)。用户 10-26：最多扣到当前拥有的钻石，不要扣负。
DebtRecycle 本身没有「只扣到 0」开关：扣不够的部分会挂欠账，从之后到账的钻石里扣。所以只能在出表时封顶。
余额 = ods_user_asset 今天最新一条带 balance 的钻石流水。
用法：python cap_by_balance.py <名单.csv>  → 同目录 <名单>_封顶.csv（加列 当前钻石余额 / 扣回钻石(封顶)）"""
import csv, io, sys, os
sys.path.insert(0, r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
src = sys.argv[1]
rows = list(csv.DictReader(io.open(src, encoding='utf-8-sig')))
inl = ','.join("'%s'" % r['玩家UID'] for r in rows)
bal = {r['user_id']: (int(r['balance']), r['created_at']) for r in execute_sql(f"""
 WITH last AS (SELECT user_id, balance, created_at, row_number() OVER (PARTITION BY user_id ORDER BY created_at DESC) rn
  FROM v1090.ods_user_asset WHERE partition_date>='2026-10-26' AND asset_id='Item_1002' AND user_id IN ({inl}) AND balance IS NOT NULL)
 SELECT user_id, balance, created_at FROM last WHERE rn=1""", 'TRINO_HF')}
miss = [r['玩家UID'] for r in rows if r['玩家UID'] not in bal]
if miss: sys.exit('没拿到余额，不出表：%s' % miss[:20])
full = cap = 0
for r in rows:
    want = int(r['扣回钻石(勋章×75)']); b, t = bal[r['玩家UID']]
    r['当前钻石余额'], r['余额时间'] = b, t
    r['扣回钻石(封顶)'] = max(0, min(want, b)); full += want; cap += r['扣回钻石(封顶)']
out = os.path.splitext(src)[0] + '_封顶.csv'
with io.open(out, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
lim = sum(1 for r in rows if r['扣回钻石(封顶)'] < int(r['扣回钻石(勋章×75)']))
zero = sum(1 for r in rows if r['扣回钻石(封顶)'] == 0)
print(f'{len(rows)} 人：原应扣 {full:,} → 封顶后 {cap:,}；被余额封顶 {lim} 人（其中余额为 0、不扣 {zero} 人）→ {out}')
