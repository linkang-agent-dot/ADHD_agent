# -*- coding: utf-8 -*-
"""合并前把某批次 MR 里「Val > 当前余额」的行刷成当前余额（余额 0 的删行，留给下一批），同步台账。
用法：python refresh_batch.py <worktree根> <批次号>"""
import sys, io, re, csv
sys.path.insert(0, r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
WT, VER = sys.argv[1], sys.argv[2]
p = WT + '/gdconfig/tsv/DebtRecycle__DebtRecycle.tsv'
raw = io.open(p, 'rb').read().decode('utf-8'); assert '\r\n' not in raw
L = raw.split('\n')
idx = [i for i, l in enumerate(L) if l[:1].isdigit() and l.split('\t')[4:5] == [VER]]
uids = [L[i].split('\t')[1] for i in idx]
inl = ','.join("'%s'" % u for u in uids)
bal = {r['user_id']: int(r['balance']) for r in execute_sql(f"""WITH x AS (SELECT user_id, balance, row_number() OVER (PARTITION BY user_id ORDER BY created_at DESC) rn
  FROM v1090.ods_user_asset WHERE partition_date>='2026-10-26' AND asset_id='Item_1002' AND user_id IN ({inl}) AND balance IS NOT NULL) SELECT user_id, balance FROM x WHERE rn=1""", 'TRINO_HF')}
chg = {}; drop = []
for i in sorted(idx, reverse=True):
    f = L[i].split('\t'); v = int(re.search(r'""Val"":(\d+)', f[3]).group(1)); b = bal.get(f[1])
    if b is None or b >= v: continue
    if b <= 0:
        drop.append(f[1]); del L[i]
    else:
        f[3] = re.sub(r'""Val"":\d+', '""Val"":%d' % b, f[3]); L[i] = '\t'.join(f)
    chg[f[1]] = max(b, 0)
io.open(p, 'wb').write('\n'.join(L).encode('utf-8'))
led = list(csv.reader(io.open('扣除台账.csv', encoding='utf-8-sig')))
for r in led[1:]:
    if r[4] == VER and r[0] in chg: r[3] = str(chg[r[0]])
csv.writer(io.open('扣除台账.csv', 'w', encoding='utf-8-sig', newline='')).writerows(led)
print('刷新', len(chg), '人（删行', len(drop), drop, '）', chg)
