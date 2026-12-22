# -*- coding: utf-8 -*-
"""集结号碎片 55014 改为只覆盖 L30-80（10-21 用户：「覆盖到80关吧，后面太后了也没必要了」）。在 !4121（cfg_winecup_rally_skill.py）基础上改：
L30-80 正好 17 个自选箱关 ⇒ 每关一个点：自选箱 -1 换碎片 ×6，最后一关 ×4（合计 100）；L81+ 的点撤掉（删碎片行=组内最后一行，自选箱 +1）。
已有碎片行的关只改数量；新增点的关整组搬到空号段 16166190+（四支已核空）。
usage: python cfg_winecup_rally_skill_l80.py <worktree> [--apply]
"""
import io, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
WT = sys.argv[1].rstrip('/'); APPLY = '--apply' in sys.argv
ROOT = WT + '/gdconfig/tsv/'
ITEM, BOX, TOTAL, PER, LO, HI, BLOCK = '55014', '9201004', 100, 6, 30, 80, 16166190
def load(n):
    raw = io.open(ROOT + n, 'rb').read(); nl = '\r\n' if b'\r\n' in raw else '\n'
    return raw.decode('utf-8').split(nl), nl
RW, nl = load('Reward__Reward.tsv')
rows_of = collections.defaultdict(list)
for i, l in enumerate(RW):
    c = l.split('\t')
    if len(c) > 5 and c[1].isdigit(): rows_of[c[1]].append(i)
LV, _ = load('ActvWineCup__ActvWineCupLevel.tsv')
lv = sorted((int(c[1]), c[4]) for c in (l.split('\t') for l in LV) if len(c) > 4 and c[0].isdigit())
def col(i, k): return RW[i].split('\t')[k]
def setc(i, k, v):
    c = RW[i].split('\t'); c[k] = v; RW[i] = '\t'.join(c)
has_frag = {L: rg for L, rg in lv if any(col(i, 3) == ITEM for i in rows_of[rg])}
targets = [(L, rg) for L, rg in lv if LO <= L <= HI and (L in has_frag or any(col(i, 3) == BOX and int(col(i, 5)) >= 2 for i in rows_of[rg]))]
assert len(targets) * PER >= TOTAL, len(targets)
qty = {L: PER for L, _ in targets}; qty[targets[-1][0]] = TOTAL - PER * (len(targets) - 1)
drop, moves = set(), []
for L, rg in lv:
    idx = rows_of[rg]
    fr = [i for i in idx if col(i, 3) == ITEM]
    bx = [i for i in idx if col(i, 3) == BOX]
    if L in has_frag and L not in qty:          # 撤点
        assert fr[0] == max(idx, key=lambda j: int(col(j, 0))), L
        drop.add(fr[0]); setc(bx[0], 5, str(int(col(bx[0], 5)) + 1))
        setc(bx[0], 11, '猜酒杯 Level %d 通关奖励：酒窖自选箱×%s（10-21 集结号碎片只覆盖 L30-80，本关撤点、自选箱还原）' % (L, col(bx[0], 5)))
        print('L%d 撤点，自选箱→%s' % (L, col(bx[0], 5)))
    elif L in qty and fr:                        # 改数量
        if col(fr[0], 5) != str(qty[L]):
            setc(fr[0], 5, str(qty[L])); print('L%d 碎片→×%d' % (L, qty[L]))
        setc(fr[0], 11, '猜酒杯 Level %d 通关奖励：集结号碎片×%d（10-21 用户：100 个集结号只覆盖 L30-80，17 个自选箱关每关一个点，等值替换自选箱 1 个）' % (L, qty[L]))
    elif L in qty:                               # 新增点：整组搬号段
        moves.append((L, idx, bx[0]))
blk = BLOCK; ins = []
for L, idx, b in moves:
    for i in idx:
        c = RW[i].split('\t')
        if i == b:
            c[5] = str(int(c[5]) - 1); c[11] = '猜酒杯 Level %d 通关奖励：酒窖自选箱 -1 → %s（10-21 集结号碎片 L30-80 均匀投放）' % (L, c[5]); bc = list(c)
        c[0] = c[14] = str(blk); blk += 1; ins.append('\t'.join(c))
    f = list(bc); f[3], f[5] = ITEM, str(qty[L])
    f[11] = '猜酒杯 Level %d 通关奖励：集结号碎片×%d（10-21 用户：100 个集结号只覆盖 L30-80，17 个自选箱关每关一个点，等值替换自选箱 1 个）' % (L, qty[L])
    f[0] = f[14] = str(blk); blk += 1; ins.append('\t'.join(f))
    drop |= set(idx); print('L%d 新增点 碎片×%d（搬到 %d-%d）' % (L, qty[L], blk - len(idx) - 1, blk - 1))
print('点数', len(qty), '合计', sum(qty.values()))
if APPLY:
    keep = [l for j, l in enumerate(RW) if j not in drop]
    at = max(j for j, l in enumerate(keep) if l.split('\t')[0].isdigit() and 16166037 <= int(l.split('\t')[0]) < BLOCK)
    io.open(ROOT + 'Reward__Reward.tsv', 'wb').write(nl.join(keep[:at + 1] + ins + keep[at + 1:]).encode('utf-8'))
    print('applied')
