# -*- coding: utf-8 -*-
"""猜酒杯关卡投 100 个集结号碎片 55014（10-21 用户：船只节日技能找一个投 100 个，$0.8/个；「等 ROI 替换自选箱」「均匀点」「得按美刀来算」「前面/BP 不投」）。
按美元：自选箱 9201004 最优项 = 传奇技能书×5 = $5（纯直购价；1h 加速按礼包实际成交 $0.4/h 只值 $3.2）⇒ 1 箱 ≈ 6 个碎片（$4.8）。
均匀：L30-100 按累计期望花费（券 $2.40×期望用券）等距打点，每个点落在最近的自选箱关，箱 -1、加一行碎片×6（最后一个点补余数）。
加行后组内行号要连续 ⇒ 整组搬到空号段 16166155+（dev/df/qa/master 四支已核空）。
usage: python cfg_winecup_rally_skill.py <worktree> [--apply]
"""
import io, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
WT = sys.argv[1].rstrip('/'); APPLY = '--apply' in sys.argv
ROOT = WT + '/gdconfig/tsv/'
TOTAL, PER, ITEM, BOX = 100, 6, '55014', '9201004'
T = {3: 5.52, 4: 8.73, 5: 12.49, 6: 17.07, 7: 22.12}; TICKET = 2.40
BLOCK = 16166155
def load(n):
    raw = io.open(ROOT + n, 'rb').read(); nl = '\r\n' if b'\r\n' in raw else '\n'
    return raw.decode('utf-8').split(nl), nl
RW, nl = load('Reward__Reward.tsv')
rows_of = collections.defaultdict(list)
for i, l in enumerate(RW):
    c = l.split('\t')
    if len(c) > 5 and c[1].isdigit(): rows_of[c[1]].append(i)
LV, _ = load('ActvWineCup__ActvWineCupLevel.tsv')
lv = sorted((int(c[1]), int(c[2]), c[4]) for c in (l.split('\t') for l in LV) if len(c) > 4 and c[0].isdigit())
seg = [(L, T[n] * TICKET, rg) for L, n, rg in lv if 30 <= L <= 100]
cum, acc = {}, 0.0
for L, c, rg in seg: acc += c; cum[L] = acc
box_lv = [(L, rg) for L, c, rg in seg if any(RW[i].split('\t')[3] == BOX and int(RW[i].split('\t')[5]) >= 2 for i in rows_of[rg])]
k = -(-TOTAL // PER)  # 17 个点
picks, used = [], set()
for j in range(k):
    target = acc * (j + 0.5) / k
    L, rg = min(((L, rg) for L, rg in box_lv if L not in used), key=lambda x: abs(cum[x[0]] - target))
    used.add(L); picks.append((L, rg))
picks.sort()
qty = [PER] * (k - 1) + [TOTAL - PER * (k - 1)]
blk = BLOCK; moves = []
for (L, rg), q in zip(picks, qty):
    idx = rows_of[rg]; grp = []
    for i in idx:
        c = RW[i].split('\t')
        if c[3] == BOX:
            c[5] = str(int(c[5]) - 1)
            c[11] = '猜酒杯 Level %d 通关奖励：酒窖自选箱 -1 → %s（10-21 集结号碎片均匀投放，箱=$5≈6碎片×$0.8）' % (L, c[5])
            box_row = list(c)
        c[0] = c[14] = str(blk); blk += 1; grp.append('\t'.join(c))
    f = list(box_row); f[3], f[5] = ITEM, str(q)
    f[11] = '猜酒杯 Level %d 通关奖励：集结号碎片×%d（10-21 用户：船只节日技能投 100 个，$0.8/个，按累计花费均匀打点，等值替换自选箱 1 个）' % (L, q)
    f[0] = f[14] = str(blk); blk += 1; grp.append('\t'.join(f))
    moves.append((idx, grp))
    print('L%-3d 累计$%-6.0f 箱 %s→%s + 集结号×%d' % (L, cum[L], [RW[i].split('\t')[5] for i in idx if RW[i].split('\t')[3] == BOX][0], int([RW[i].split('\t')[5] for i in idx if RW[i].split('\t')[3] == BOX][0]) - 1, q))
print('合计', sum(qty), '个，%d 个点，号段 %d-%d' % (k, BLOCK, blk - 1))
if APPLY:
    drop = {i for idx, _ in moves for i in idx}
    ins = [g for _, grp in moves for g in grp]
    keep = [l for j, l in enumerate(RW) if j not in drop]
    at = max(j for j, l in enumerate(keep) if l.split('	')[0].isdigit() and 16166037 <= int(l.split('	')[0]) < BLOCK)
    out = keep[:at + 1] + ins + keep[at + 1:]
    io.open(ROOT + 'Reward__Reward.tsv', 'wb').write(nl.join(out).encode('utf-8'))
    print('applied')
