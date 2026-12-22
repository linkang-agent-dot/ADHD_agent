# -*- coding: utf-8 -*-
"""策略对比: 同样 $200, 不同花法能拿到多少券"""
import collections, random, importlib.util, sys
spec = importlib.util.spec_from_file_location('vs', 'voyage_sim.py')
vs = importlib.util.module_from_spec(spec); spec.loader.exec_module(vs)


def simulate(budget, strategy, days=7, island_group='9', oth_group='108', seed=None):
    random.seed(seed)
    board = vs.build_board(island_group); N = len(board)
    tiers, laps = vs.prg_tiers(), vs.lap_tiers(oth_group)
    legal = [i for i in range(N) if board[i][0] not in ('1', '3') and board[i][1] > 0]
    lw = [board[i][1] for i in legal]

    def shells_fill(cur):
        while len(cur) < 4:
            c = random.choices(legal, weights=lw, k=1)[0]
            if c not in cur: cur.append(c)
        return cur

    shells = shells_fill([])
    pos = coin = dice = pdice = lap = prg = pidx = prep = six = 0
    spent = 0.0; piggy_today = False; ach = list(vs.ACHIEVE)
    used = set(); lapdone = set(); log = collections.Counter()
    # 策略: chain_cap = 当天链式最多买到哪个价位; reserve = 给存钱罐留多少钱
    chain_cap, reserve = strategy

    def buy(p, d, pd=0, tag='', ignore_reserve=False):
        nonlocal spent, dice, pdice
        cap = budget if ignore_reserve else budget - reserve
        if spent + p > cap + 1e-9: return False
        spent += p; dice += d; pdice += pd; log[tag] += 1; return True

    for _ in range(days):
        if piggy_today: six = 0
        piggy_today = False; used = set(); dice += vs.DAILY_FREE_DICE
        ci = 0
        while ci < len(vs.CHAIN):
            p, d, pd, lim = vs.CHAIN[ci]
            if p == 0:
                dice += d; log['free'] += 1; ci += 1; continue
            if p > chain_cap: break
            ok = False
            for _k in range(lim):
                if buy(p, d, pd, 'chain$%s' % p): ok = True
                else: break
            if not ok: break
            ci += 1
        while dice > 0 or pdice > 0:
            if pdice > 0:
                best, bs = 1, -1.0
                for s in range(1, 7):
                    t = (pos + s) % N
                    tw = sum(w for _, _, w in board[t][2]) or 1
                    e = sum(c * w for i, c, w in board[t][2] if i == vs.COIN) / tw
                    sc = e + (500 if t in shells else 0) + (300 if s == 6 else 0)
                    if sc > bs: bs, best = sc, s
                step = best; pdice -= 1
            else:
                step = random.randint(1, 6); dice -= 1
            if step == 6: six += 1
            n = pos + step
            if n >= N: lap += 1
            pos = n % N
            g = vs.pick(board[pos][2])
            if g:
                if g[0] == vs.COIN: coin += g[1]
                elif g[0] == vs.PDICE: pdice += g[1]
                elif g[0] == vs.DICE: dice += g[1]
            if pos in shells:
                shells.remove(pos); prg += 1; shells = shells_fill(shells)
                while pidx < len(tiers) and prg >= tiers[pidx][0]:
                    _, iid, c = tiers[pidx]
                    if iid == vs.DICE: dice += c
                    elif iid == vs.COIN: coin += c
                    pidx += 1
                if pidx >= len(tiers) and len(tiers) >= 2:
                    gap = tiers[-1][0] - tiers[-2][0]; _, iid, c = tiers[-1]
                    while prg >= tiers[-1][0] + gap * (prep + 1):
                        prep += 1
                        if iid == vs.DICE: dice += c
                        elif iid == vs.COIN: coin += c
            for need, d in laps:
                if lap >= need and need not in lapdone: lapdone.add(need); dice += d
            for item in list(ach):
                p, d, need = item
                if lap >= need and buy(p, d, 0, 'ach$%s' % p): ach.remove(item)
            for k, (p, d, need) in enumerate(vs.PIGGY):
                if k not in used and six >= need and buy(p, d, 0, 'piggy$%s' % p, ignore_reserve=True):
                    used.add(k); piggy_today = True
    return coin, spent, log


STRATS = [
    ('全链式(买到$99.99)',        (99.99, 0)),
    ('链式只到$19.99',            (19.99, 0)),
    ('链式只到$9.99',             (9.99, 0)),
    ('链式到$9.99+留$120给存钱罐', (9.99, 120)),
    ('链式到$19.99+留$100',       (19.99, 100)),
    ('链式到$4.99+留$150',        (4.99, 150)),
]
runs = 300
print('%-28s %9s %9s %8s' % ('策略($200预算)', '实花', '券', '券/$'))
best = None
for name, s in STRATS:
    tc = ts = 0.0
    for i in range(runs):
        c, sp, lg = simulate(200, s, seed=2000 + i); tc += c; ts += sp
    tc /= runs; ts /= runs
    print('%-28s %9.2f %9.0f %8.1f' % (name, ts, tc, tc / max(ts, 1)))
    if best is None or tc > best[1]: best = (name, tc, s)
print('\n最优策略 = %s -> %.0f 券' % (best[0], best[1]))
c, sp, lg = simulate(200, best[2], seed=11)
print('明细样本:', dict(lg))
