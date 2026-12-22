# 收口 12-01：伤害 7 档（用户 12-01 定）× 维持原值 / ×0.5 两套真跑结果 → 体验路径表、分阶段曲线、集市兑换档 → final.json
import json, statistics as st, sys
sys.stdout.reconfigure(encoding='utf-8')
W = 'E:/X3Worktrees/mm-sim-20261201/runs/final_'
CALC = r'C:/ADHD_agent/KB/产出-数值设计/X3_12月圣诞节/异族大富翁_数值_20261125/_计算/'
PATHS = json.load(open('paths.json', encoding='utf-8'))

# 官方快照价本（钓鱼案 sources/per_bait；11-26 四玩法 ROI 对照同源），500 钻 = $1
P = {'1002': 1, '55100': 300, '55101': 600, '11002': 66.6666, '11003': 400, '11004': 800, '19003': 1000, '165905': 300, '52003': 5000}
# 集市（m4 ActvExchange 15100300~313 / 400~413，照抄黑五 P2 ContentID 1359）
SHELF_VALUE = [('19003', 100, 100, '传奇技能书'), ('55100', 40, 300, '高级木板'), ('52003', 1000, 20, '万能传奇信物'),
               ('55101', 120, 50, '神秘金属'), ('11003', 100, 10**9, '30分钟加速')]
CARD_SHELF = [(1000, 3), (2500, 19)]
DMG = dict(base=dict(T=[300, 1000, 2200, 4400, 6300, 9500, 11100], sig=[4, 6, 4, 10, 6, 0, 10], card=[0, 0, 2, 2, 2, 2, 0]),
           half=dict(T=[300, 1000, 2200, 4400, 6300, 9500, 11100], sig=[2, 3, 2, 5, 3, 0, 5], card=[0, 0, 2, 2, 2, 2, 0]))
ACH_K = [2, 3, 6, 12, 18, 30]


def coin_value(coins):
    v, left = 0.0, coins
    for i, c, lim, _ in sorted(SHELF_VALUE, key=lambda s: -P[s[0]] / s[1]):
        take = min(left, c * lim); v += take * P[i] / c; left -= take
        if left <= 0: break
    return v


def market(coins):
    """两种逛法：价值优先（主口径估值用）/ 卡优先（先把 22 张卡换满）"""
    val, left = [], coins
    for i, c, lim, nm in sorted(SHELF_VALUE, key=lambda s: -P[s[0]] / s[1]):
        n = min(lim, int(left // c)); left -= n * c
        if n: val.append(f'{nm} {n}/{lim if lim < 10**8 else "不限"}')
    cards, left2 = 0, coins
    for c, lim in CARD_SHELF:
        n = min(lim, int(left2 // c)); cards += n; left2 -= n * c
    return dict(value_first=val, card_first_cards=cards, card_first_left=left2)


def dmg_rewards(d, V):
    return sum(g for t, g in zip(V['T'], V['sig']) if d >= t), sum(g for t, g in zip(V['T'], V['card']) if d >= t), sum(1 for t in V['T'] if d >= t)


def value(items):
    v = sum(q * P[i] for i, q in items.items() if i in P)
    return v + coin_value(items.get('1202', 0))


# ---- 现役黑五 P2 大富翁（AO102816）同骰数解析模型（同 模拟_20261201/analyze.py current()） ----
cur = json.load(open(CALC + 'current_vector.json', encoding='utf-8'))
PER_ROLL = {k: v / cur['rolls'] for k, v in cur['island_vector'].items()}
PEARL = [(1, 5), (3, 5), (6, 5), (10, 6), (14, 6), (18, 6), (24, 7), (30, 7), (36, 7), (44, 8), (52, 8), (60, 8), (68, 9), (78, 9), (88, 10), (98, 12), (108, 14)]
STAGE = [(20, '52003', 2), (50, '52003', 2), (100, '52003', 3), (150, '52003', 3), (250, '52003', 4), (350, 'card', 2), (500, '52003', 5),
         (600, '52003', 5), (700, 'card', 2), (1000, 'card', 2), (1000, '52003', 6), (1500, 'card', 2), (1800, '52003', 10)]


def current(E, spec=0, scale=1.0):
    if E <= 0: return dict(rolls=0, items={}, cards=0, signets=0)
    r = E + spec
    for _ in range(300):
        r2 = E + spec + sum(c for n, c in PEARL if r / 6 >= n) + (1.4 * (r / 6 - 108) if r / 6 > 108 else 0) + r * PER_ROLL['1058']
        if abs(r2 - r) < 1e-7: break
        r = r2
    items = {k: v * r * scale for k, v in PER_ROLL.items() if k != '1058'}
    sig = sum(q for n, i, q in STAGE if i == '52003' and r >= n) * scale
    items['52003'] = items.get('52003', 0) + sig
    return dict(rolls=r, items=items, cards=sum(q for n, i, q in STAGE if i == 'card' and r >= n), signets=items['52003'])


out = dict(paths={}, curves={}, reach={})
for fx in ['base', 'half']:
    V = DMG[fx]; key = 'B' if fx == 'base' else 'half'
    rows = []
    for p in PATHS:
        r = json.load(open(W + f"{key}_path_{p['key']}.json", encoding='utf-8'))
        F = r['Final']['Runs']; items = dict(r['Final']['ItemsMean'])
        dr = [dmg_rewards(x['Damage'], V) for x in F]
        items['52003'] = items.get('52003', 0) + st.mean(x[0] for x in dr)
        v = value(items)
        c = current(p['dice'], p['spec'], 1.0 if fx == 'base' else 0.5); vc = value(c['items'])
        rows.append(dict(key=p['key'], name=p['name'], usd=p['usd'], dice=p['dice'], spec=p['spec'], buy=p['buy'],
                         kills=st.mean(x['Kills'] for x in F), recov=st.mean(x['Recov'] for x in F), refunds=st.mean(x['Refunds'] for x in F),
                         dmg=st.mean(x['Damage'] for x in F), tiers=st.mean(x[2] for x in dr), tiers_p10=sorted(x[2] for x in dr)[len(dr) // 10],
                         signets=items['52003'], sig_dmg=st.mean(x[0] for x in dr), cards=st.mean(x[1] for x in dr),
                         ach=st.mean(sum(1 for k in ACH_K if x['Kills'] >= k) for x in F), six=st.mean(x['Six'] for x in F),
                         spec_used=st.mean(x['SpecUsed'] for x in F), coins=items.get('1202', 0), market=market(items.get('1202', 0)),
                         value_usd=v / 500, roi=(v / 500 / p['usd']) if p['usd'] else None,
                         cur_value_usd=vc / 500, cur_roi=(vc / 500 / p['usd']) if p['usd'] else None, vs_cur=v / vc - 1,
                         cur_cards=c['cards'], cur_signets=c['signets'], items={k: round(q, 2) for k, q in items.items()}))
    out['paths'][fx] = rows
    # 曲线
    cv = json.load(open(W + f'{key}_curve.json', encoding='utf-8')); CP = {c['External']: c for c in cv['Checkpoints']}
    def state(e):
        if e == 0: return dict(items={}, kills=0, recov=0, dmg=0, refund=0)
        c = CP[e]; items = dict(c['ItemsMean']); dr = [dmg_rewards(d, V) for d in c['Damage']]
        items['52003'] = items.get('52003', 0) + st.mean(x[0] for x in dr)
        return dict(items=items, kills=st.mean(c['Kills']), recov=st.mean(c['Recov']), dmg=st.mean(c['Damage']), refund=st.mean(c['Refunds']))
    bands = []
    for a, b in [(0, 50), (50, 150), (150, 300), (300, 700), (700, 1000), (1000, 1500)]:
        A, B = state(a), state(b); ca, cb = current(a, 0, 1 if fx == 'base' else .5), current(b, 0, 1 if fx == 'base' else .5)
        bands.append(dict(band=f'{a}-{b}', rate=(value(B['items']) - value(A['items'])) / (b - a) / 500,
                          cur_rate=(value(cb['items']) - value(ca['items'])) / (b - a) / 500,
                          kills=B['kills'], recov=B['recov'], dmg=B['dmg'], refund_rate=(B['refund'] - A['refund']) / (b - a)))
    out['curves'][fx] = bands
    fine = []
    prev = state(0); pc = current(0)
    for e in range(10, 1501, 10):
        s = state(e); c = current(e, 0, 1 if fx == 'base' else .5)
        fine.append(dict(e=e, cum=value(s['items']) / e / 500, cur_cum=value(c['items']) / e / 500))
    out['curves'][fx + '_fine'] = fine
    if fx == 'base':
        N = len(cv['Checkpoints'][0]['Kills'])
        def reach(metric, thr):
            pts = sorted(next((c['External'] for c in cv['Checkpoints'] if c[metric][r] >= thr), 99999) for r in range(N))
            return dict(p10=pts[N // 10], p50=pts[N // 2], p90=pts[N * 9 // 10])
        out['reach'] = dict(dmg=[dict(need=t, sig=g, card=cd, **reach('Damage', t)) for t, g, cd in zip(V['T'], V['sig'], V['card'])],
                            kills=[dict(k=k, **reach('Kills', k)) for k in ACH_K], six=[dict(n=n, **reach('Six', n)) for n in (10, 20, 30)])
json.dump(out, open('final.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for fx in ['base', 'half']:
    print('==', fx)
    for r in out['paths'][fx]:
        print(r['name'], r['usd'], r['dice'], 'kill', round(r['kills'], 1), 'recov', round(r['recov'], 1), 'tier', round(r['tiers'], 2), 'sig', round(r['signets'], 1), 'card', round(r['cards'], 2),
              'coins', round(r['coins']), r['market']['card_first_cards'], 'val$', round(r['value_usd']), 'roi', r['roi'] and round(r['roi'], 2), 'cur', r['cur_roi'] and round(r['cur_roi'], 2),
              'vs', round(r['vs_cur'] * 100, 1), 'curcard', r['cur_cards'], 'ach', round(r['ach'], 2), 'spec', round(r['spec_used'], 1))
    print([(b['band'], round(b['rate'], 2), round(b['cur_rate'], 2)) for b in out['curves'][fx]])
print(out['reach'])
