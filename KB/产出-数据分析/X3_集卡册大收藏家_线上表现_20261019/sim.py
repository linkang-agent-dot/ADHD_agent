# -*- coding: utf-8 -*-
"""① 用大收藏家线上数据校准「开 N 包 → 集到几张 / 几组」模型；② 套到黑五 54 张册做投放推演。结果并进 gt.json 的 sim 段。
模型：每包 1 张卡，先按卡包星级概率定星，再在该星级卡池里均匀抽（服务端是全服共享洗牌袋，对单个玩家近似均匀随机）。
"""
import json, io, os, math, random, collections
D = os.path.dirname(os.path.abspath(__file__))
L = lambda n: json.load(io.open(os.path.join(D, 'data', n + '.json'), encoding='utf-8'))
gt = json.load(io.open(os.path.join(D, 'gt.json'), encoding='utf-8'))
# 卡包 -> 星级概率（Reward 825247~825252，origin/dev_festival）
MIX = {'o3': {3: .7, 4: .3}, 'o4': {3: .5, 4: .35, 5: .15}, 'o5': {4: .7, 5: .3}, 'p3': {3: 1}, 'p4': {4: 1}, 'p5': {5: 1}}
POOL = {3: 46, 4: 36, 5: 62}


def pct(a, q):
    a = sorted(a); i = (len(a) - 1) * q; lo = int(i); hi = min(lo + 1, len(a) - 1)
    return round(a[lo] + (a[hi] - a[lo]) * (i - lo), 1)


# ---------- ① 校准
life = collections.Counter(); lifek = collections.defaultdict(lambda: collections.Counter())
for m in ('06', '07', '08', '09', '10'):
    for r in L(f'life_open_m{m}'):
        for f in MIX:
            lifek[r['user_id']][f] += r[f] or 0
hold = {r['user_id']: r for r in L('u_hold')}
base = {}
for k in range(5):
    for r in L(f'u_base_{k}'):
        base[r['user_id']] = r
rows = []
for u, c in lifek.items():
    if u not in base:
        continue  # 余额快照只覆盖近期活跃玩家，只拿 MAU 内的人校准
    k = collections.Counter()
    for f, n in c.items():
        for s, p in MIX[f].items():
            k[s] += n * p
    tot = sum(c.values())
    pred = sum(POOL[s] * (1 - math.exp(-k[s] / POOL[s])) for s in POOL)
    act = hold[u]['n_cards'] if u in hold else 0
    rows.append((tot, pred, act))
BIN = [(1, 49), (50, 99), (100, 199), (200, 299), (300, 449), (450, 599), (600, 799), (800, 999), (1000, 1499), (1500, 10 ** 9)]
calib = []
for lo, hi in BIN:
    a = [r for r in rows if lo <= r[0] <= hi]
    if not a:
        continue
    calib.append(dict(packs=f'{lo}-{hi}' if hi < 10 ** 9 else f'{lo}+', n=len(a), pred_p50=pct([x[1] for x in a], .5),
                      act_p50=pct([x[2] for x in a], .5), act_p25=pct([x[2] for x in a], .25), act_p75=pct([x[2] for x in a], .75)))
core_life = [sum(lifek[u].values()) for u, r in base.items() if r['d7'] >= 6]
gt['sim'] = dict(calib=calib, n_calib=len(rows),
                 core_life_packs=dict(p25=pct(core_life, .25), p50=pct(core_life, .5), p75=pct(core_life, .75), p90=pct(core_life, .9)))

# ---------- ② 黑五 54 张册推演（设计 v0.1：6 组，3/4/5★ = 27/20/7）
BF_GROUPS = [(7, 2, 0), (6, 3, 0), (5, 3, 1), (4, 4, 1), (3, 4, 2), (2, 4, 3)]
cards = []
for gi, (a, b, c) in enumerate(BF_GROUPS):
    cards += [(gi, 3)] * a + [(gi, 4)] * b + [(gi, 5)] * c
pool = collections.defaultdict(list)
for i, (g, s) in enumerate(cards):
    pool[s].append(i)
PK = {'混星包(3★60/4★30/5★10)': {3: .6, 4: .3, 5: .1}, '高星包(4★80/5★20)': {4: .8, 5: .2}}
rnd = random.Random(20261019)


def run(n_mix, n_high, n_fill, trials=4000):
    """n_mix 张混星包 + n_high 张高星包 + n_fill 张补缺包（Reward 类型7：每次给持有最少的那张 = 必出新卡，候选=全册）"""
    res = []
    for _ in range(trials):
        own = [0] * 54
        for n, mix in ((n_mix, PK['混星包(3★60/4★30/5★10)']), (n_high, PK['高星包(4★80/5★20)'])):
            for _ in range(n):
                x = rnd.random(); acc = 0
                for s, p in mix.items():
                    acc += p
                    if x < acc:
                        break
                own[rnd.choice(pool[s])] += 1
        for _ in range(n_fill):
            # 补缺：持有最少的卡里按组序取第一张（服务端按候选列表顺序遍历取最小）
            m = min(own); own[own.index(m)] += 1
        distinct = sum(1 for x in own if x > 0)
        comp = [all(own[i] > 0 for i, (g, s) in enumerate(cards) if g == gi) for gi in range(6)]
        first_k = 0
        for c in comp:
            if c:
                first_k += 1
            else:
                break
        res.append((distinct, sum(comp), first_k, comp))
    d = [r[0] for r in res]
    return dict(n_mix=n_mix, n_high=n_high, n_fill=n_fill, total=n_mix + n_high + n_fill,
                distinct_p50=pct(d, .5), distinct_p25=pct(d, .25), distinct_p75=pct(d, .75),
                half_rate=round(sum(1 for x in d if x >= 27) / len(d) * 100, 1),
                g_rate=[round(sum(1 for r in res if r[3][gi]) / len(res) * 100, 1) for gi in range(6)],
                first2=round(sum(1 for r in res if r[2] >= 2) / len(res) * 100, 1),
                first3=round(sum(1 for r in res if r[2] >= 3) / len(res) * 100, 1),
                full=round(sum(1 for r in res if r[1] == 6) / len(res) * 100, 1))


scen = []
for n in (20, 30, 45, 60, 80, 100, 130, 160, 200):
    scen.append(dict(kind='纯随机混星包', **run(n, 0, 0)))
for n_mix, n_fill in ((30, 10), (40, 15), (45, 20), (60, 20), (60, 30), (80, 30)):
    scen.append(dict(kind='混星包+补缺包', **run(n_mix, 0, n_fill)))
gt['sim']['bf'] = scen

def run2(n_mix, fill_per_group, trials=3000):
    """n_mix 张混星包 + 组定向补缺包（Reward 类型7，候选=该组 9 张；fill_per_group={组序: 张数}，在随机包之后开）"""
    res = []
    for _ in range(trials):
        own = [0] * 54
        for _ in range(n_mix):
            x = rnd.random(); acc = 0
            for s, p in PK['混星包(3★60/4★30/5★10)'].items():
                acc += p
                if x < acc:
                    break
            own[rnd.choice(pool[s])] += 1
        for gi, n in fill_per_group.items():
            idx = [i for i, (g, s) in enumerate(cards) if g == gi]
            for _ in range(n):
                m = min(own[i] for i in idx); j = next(i for i in idx if own[i] == m); own[j] += 1
        d = sum(1 for x in own if x > 0)
        comp = [all(own[i] > 0 for i, (g, s) in enumerate(cards) if g == gi) for gi in range(6)]
        fk = 0
        for c in comp:
            if not c: break
            fk += 1
        res.append((d, sum(comp), fk, comp))
    d = [r[0] for r in res]
    return dict(n_mix=n_mix, fill=sum(fill_per_group.values()), distinct_p50=pct(d, .5),
                g_rate=[round(sum(1 for r in res if r[3][gi]) / len(res) * 100, 1) for gi in range(6)],
                first2=round(sum(1 for r in res if r[2] >= 2) / len(res) * 100, 1),
                first3=round(sum(1 for r in res if r[2] >= 3) / len(res) * 100, 1),
                half=round(sum(1 for x in d if x >= 27) / len(d) * 100, 1),
                full=round(sum(1 for r in res if r[1] == 6) / len(res) * 100, 1))


grid = []
for fname, fp in (('无补缺', {}), ('组1-3各补3张', {0: 3, 1: 3, 2: 3}), ('组1-3各补5张', {0: 5, 1: 5, 2: 5})):
    for n in (20, 30, 45, 60, 90, 120, 160):
        grid.append(dict(fill_cfg=fname, **run2(n, fp)))
gt['sim']['grid'] = grid

gt['sim']['bf_groups'] = BF_GROUPS
json.dump(gt, io.open(os.path.join(D, 'gt.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
[print(g) for g in gt['sim']['grid']]


# ---------- ③ 补缺包发得早 vs 晚（先开补缺再开随机 = 最差情况）
def run_early(n_mix, fill_per_group, trials=3000):
    res = []
    for _ in range(trials):
        own = [0] * 54
        for gi, n in fill_per_group.items():
            idx = [i for i, (g, s) in enumerate(cards) if g == gi]
            for _ in range(n):
                m = min(own[i] for i in idx); j = next(i for i in idx if own[i] == m); own[j] += 1
        for _ in range(n_mix):
            x = rnd.random(); acc = 0
            for s, p in PK['混星包(3★60/4★30/5★10)'].items():
                acc += p
                if x < acc:
                    break
            own[rnd.choice(pool[s])] += 1
        comp = [all(own[i] > 0 for i, (g, s) in enumerate(cards) if g == gi) for gi in range(6)]
        fk = 0
        for c in comp:
            if not c: break
            fk += 1
        res.append((sum(1 for x in own if x > 0), fk))
    return dict(n_mix=n_mix, fill=sum(fill_per_group.values()), distinct_p50=pct([r[0] for r in res], .5),
                first2=round(sum(1 for r in res if r[1] >= 2) / len(res) * 100, 1),
                first3=round(sum(1 for r in res if r[1] >= 3) / len(res) * 100, 1))


gt['sim']['early'] = [run_early(n, {0: 5, 1: 5, 2: 5}) for n in (30, 45, 90)]
json.dump(gt, io.open(os.path.join(D, 'gt.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(gt['sim']['early'])
