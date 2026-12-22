# -*- coding: utf-8 -*-
"""猜酒杯成就礼包（AchievePack 122 / Pack 920101-110 / Reward 92501-92510）按挖孔 AchievePack 121 重做（10-21 用户：「关卡要求应该按照挖孔的来设计」「100 关谁买，到 50 关差不多了」「放大镜可以删掉，纪念卡放第一个」）。
- 解锁关卡 1/5/10/20/30/40/50/60/80/100 → 5/10/15/20/25/30/35/40/45/50（= 挖孔前 10 档）
- 价格/价格档 ID（Pack col6/col7）照抄挖孔同档：208511-515, 208517-521
- 内容 = 挖孔同档：铲 ÷12 → 券（坑深比 12），钻石/VIP 同值；纪念卡 180092 → 猜酒杯卡 180110，同数量，排第一；不再给放大镜
- 奖励组整组重建到 16166200+（四支已核空），DisplayOrder = 行号
usage: python cfg_winecup_achpack_dig.py <worktree> [--apply]
"""
import io, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = sys.argv[1].rstrip('/') + '/gdconfig/tsv/'; APPLY = '--apply' in sys.argv
LV = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50]
OURS = ['92010%d' % i for i in range(1, 10)] + ['920110']
DIG = ['208511', '208512', '208513', '208514', '208515', '208517', '208518', '208519', '208520', '208521']
TICKET, CARD_DIG, CARD = '9201001', '180092', '180110'
BLOCK = 16166200
def load(n):
    raw = io.open(ROOT + n, 'rb').read(); nl = '\r\n' if b'\r\n' in raw else '\n'
    return raw.decode('utf-8').split(nl), nl
def save(n, L, nl): io.open(ROOT + n, 'wb').write(nl.join(L).encode('utf-8'))
P, pnl = load('Pack__Pack.tsv'); pi = {l.split('\t')[0]: i for i, l in enumerate(P)}
PRICE = {c[0]: '%.2f' % (int(c[1]) / 100) for c in (l.split('	') for l in load('Pack__PackPrice.tsv')[0]) if len(c) > 1 and c[0].isdigit() and c[1].isdigit()}  # 价格以价格档为准：挖孔 208517 col6=99.99 但档 116=$49.99
RW, rnl = load('Reward__Reward.tsv')
rows_of = {}
for i, l in enumerate(RW):
    c = l.split('\t')
    if len(c) > 5 and c[1].isdigit(): rows_of.setdefault(c[1], []).append(i)
new_rows, drop, blk = [], set(), BLOCK
for k, (ours, dig, lv) in enumerate(zip(OURS, DIG, LV)):
    o = P[pi[ours]].split('\t'); d = P[pi[dig]].split('\t')
    o[6], o[7] = PRICE[d[7]], d[7]
    o[2] = '猜酒杯成就礼包 通关≥%d关 %s' % (lv, o[6])
    P[pi[ours]] = '\t'.join(o)
    rg = o[13]; dg = d[13]
    tmpl = RW[rows_of[rg][0]].split('\t')
    items = []
    for j in rows_of[dg]:
        c = RW[j].split('\t'); iid, n = c[3], int(c[5])
        if iid == '8501001': items.append((TICKET, max(1, round(n / 12))))
        elif iid == CARD_DIG: items.insert(0, (CARD, n))
        else: items.append((iid, n))
    if items and items[0][0] != CARD and any(x[0] == CARD for x in items):
        items.sort(key=lambda x: x[0] != CARD)
    for iid, n in items:
        c = list(tmpl); c[0] = c[14] = str(blk); blk += 1; c[3], c[5] = iid, str(n)
        c[11] = '猜酒杯成就礼包 通关≥%d关 $%s：%s×%d（10-21 照挖孔成就礼包同档 %s，铲÷12→券，纪念卡排第一，不给放大镜）' % (lv, o[6], iid, n, dig)
        new_rows.append('\t'.join(c))
    drop |= set(rows_of[rg])
    print('L%-2d $%-6s 价格档%s  %s' % (lv, o[6], d[7], ' + '.join('%s×%d' % x for x in items)))
A, anl = load('Pack__AchievePack.tsv')
for i, l in enumerate(A):
    c = l.split('\t')
    if c[0] == '122':
        print('AchievePack 122 关卡', c[7], '→', '|'.join(map(str, LV))); c[7] = '|'.join(map(str, LV)); A[i] = '\t'.join(c)
if APPLY:
    keep = [l for j, l in enumerate(RW) if j not in drop]
    at = max(j for j, l in enumerate(keep) if l.split('\t')[0].isdigit() and 16166037 <= int(l.split('\t')[0]) < BLOCK)
    save('Reward__Reward.tsv', keep[:at + 1] + new_rows + keep[at + 1:], rnl); save('Pack__Pack.tsv', P, pnl); save('Pack__AchievePack.tsv', A, anl)
    print('applied rows', len(new_rows), '号段', BLOCK, '-', blk - 1)
