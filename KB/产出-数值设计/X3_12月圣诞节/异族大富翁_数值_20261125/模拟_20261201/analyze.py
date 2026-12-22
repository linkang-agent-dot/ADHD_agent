# 汇总：价值口径 → 分阶段曲线 → 分玩家档 → 现役同档对比 → 调整方案（×0.5 / 前期压平）→ results/results.json
import json, statistics as st, sys
sys.stdout.reconfigure(encoding='utf-8')
W = 'E:/X3Worktrees/mm-sim-20261201/runs/'
CALC = r'C:/ADHD_agent/KB/产出-数值设计/X3_12月圣诞节/异族大富翁_数值_20261125/_计算/'
TIERS = json.load(open('tiers.json', encoding='utf-8'))

# ---------- 1. 价值口径 ----------
# 官方快照价本（钓鱼案 sources/per_bait/官方完整道具价值摘录.json + 整活动价值复核.json；11-26 四玩法 ROI 对照用的同一份，500 钻/$）
P_OFF = {'1002': 1, '55100': 300, '55101': 600, '11002': 66.6666, '11003': 400, '11004': 800, '19003': 1000, '165905': 300, '52003': 5000}
# v0.1 数值稿价本（x3_pack_rate_compare.py 锚，偏低）
P_V01 = {'1002': 1, '55100': 50, '55101': 125, '11002': 67, '11003': 400, '11004': 800, '19003': 500, '165905': 170, '52003': 1000}
# 集市（黑五 P2 模板 ActvExchange ContentID 1359，origin/dev_festival）：可估价货架 (道具, 单价币, 限购)，卡/皮/宝箱不估
MARKET = [('19003', 100, 100), ('55100', 40, 300), ('52003', 1000, 20), ('55101', 120, 50), ('11003', 100, 10**9)]


def coin_value(coins, price):
    shelf = sorted(((price[i] / c, c * lim) for i, c, lim in MARKET), reverse=True)
    v, left = 0.0, coins
    for per, cap in shelf:
        take = min(left, cap); v += take * per; left -= take
        if left <= 0: break
    return v


DICE_ANCHOR = 500   # 1 骰 = 1 罗盘 = 500 钻 = $1（任务口径；v0.1 同）
DMG_T = [300, 1000, 2200, 4400, 9500]; DMG_SIG = [4, 6, 4, 10, 6]; DMG_CARD = [0, 0, 2, 2, 4]
ACH_K = [2, 3, 6, 12, 18, 30]; ACH_USD = [1.99, 4.99, 9.99, 19.99, 49.99, 99.99]; ACH_DICE = [4, 11, 22, 45, 113, 225]
PIGGY = [10, 20, 30]


# ⑥ 备选「6 档」：在现役 1000 次使用（≈780 外部骰 ≈6,300 伤害）补一档，把终档的 6 信物 + 2 卡挪过来；总量仍 30 信物 / 8 卡
V6 = dict(T=[300, 1000, 2200, 4400, 6300, 9500], sig=[4, 6, 4, 10, 6, 0], card=[0, 0, 2, 2, 2, 2])
# 可选第 7 档：现役 1800 次使用（≈1,390 外部骰 ≈11,100 伤害）的 10 信物，异族 v0.1 没有承接
V7 = dict(T=V6['T'] + [11100], sig=V6['sig'] + [10], card=V6['card'] + [0])
BASE = dict(T=DMG_T, sig=DMG_SIG, card=DMG_CARD)


def dmg_rewards(dmg, sig=DMG_SIG, T=DMG_T, card=DMG_CARD):
    s = sum(g for t, g in zip(T, sig) if dmg >= t)
    c = sum(g for t, g in zip(T, card) if dmg >= t)
    return s, c


def value(items, price, coin_mode, scale=1.0):
    """核心价值（钻）：玩法掉落 + 伤害档信物；不含返骰/指定骰/纪念卡（同 11-26 口径，入场道具不估）"""
    v = 0.0
    for i, q in items.items():
        if i in price: v += q * price[i] * scale
    coins = items.get('1202', 0) * scale
    v += coins * 1 if coin_mode == 'c1' else coin_value(coins, price)
    return v


M = '官方价+集市兑换（主口径）'
CALIBERS = {M: (P_OFF, 'mkt'), '官方价+代币1钻': (P_OFF, 'c1'), 'v0.1价本+代币1钻': (P_V01, 'c1')}

# ---------- 2. 现役黑五 P2 大富翁（AO102816）任意骰数模型（calc_current.py 均匀模型推广） ----------
cur = json.load(open(CALC + 'current_vector.json', encoding='utf-8'))
PER_ROLL = {k: v / cur['rolls'] for k, v in cur['island_vector'].items()}
PEARL = [(1, 5), (3, 5), (6, 5), (10, 6), (14, 6), (18, 6), (24, 7), (30, 7), (36, 7), (44, 8), (52, 8), (60, 8), (68, 9), (78, 9), (88, 10), (98, 12), (108, 14)]
# ActvVoyageOtherReward Group 114（origin/dev_festival）：NeedTime=罗盘使用次数（含回流）
STAGE = [(20, '52003', 2), (50, '52003', 2), (100, '52003', 3), (150, '52003', 3), (250, '52003', 4), (350, 'card', 2), (500, '52003', 5),
         (600, '52003', 5), (700, 'card', 2), (1000, 'card', 2), (1000, '52003', 6), (1500, 'card', 2), (1800, '52003', 10)]


def pearl_refund(shells):
    r = sum(c for n, c in PEARL if shells >= n)
    if shells > 108: r += 1.4 * (shells - 108)
    return r


def current(E, spec=0):
    if E <= 0 and spec <= 0: return dict(rolls=0, refund=0, items={}, stage_signets=0, cards=0)
    r = E + spec
    for _ in range(300):
        r2 = E + spec + pearl_refund(r / 6) + r * PER_ROLL['1058']
        if abs(r2 - r) < 1e-7: break
        r = r2
    items = {k: v * r for k, v in PER_ROLL.items() if k != '1058'}
    sig = sum(q for n, i, q in STAGE if i == '52003' and r >= n); card = sum(q for n, i, q in STAGE if i == 'card' and r >= n)
    items['52003'] = items.get('52003', 0) + sig
    return dict(rolls=r, refund=r - E - spec - r * PER_ROLL['1058'], items=items, stage_signets=sig, cards=card)


# ---------- 3. 分阶段曲线（新号 0→1500 骰，1000 人） ----------
cv = json.load(open(W + 'curve_1500.json', encoding='utf-8'))
CP = {c['External']: c for c in cv['Checkpoints']}
N = len(cv['Checkpoints'][0]['Kills'])


def cp_state(e, sig=DMG_SIG, V=None):
    if e == 0: return dict(items={}, kills=0, recov=0, dmg=0, refund=0, sig_d=0, card=0, six=0)
    c = CP[e]; items = dict(c['ItemsMean'])
    sd = [dmg_rewards(d, V['sig'], V['T'], V['card']) if V else dmg_rewards(d, sig) for d in c['Damage']]
    items['52003'] = items.get('52003', 0) + st.mean(x[0] for x in sd)
    return dict(items=items, kills=st.mean(c['Kills']), recov=st.mean(c['Recov']), dmg=st.mean(c['Damage']),
                refund=st.mean(c['Refunds']), sig_d=st.mean(x[0] for x in sd), card=st.mean(x[1] for x in sd), six=st.mean(c['Six']))


BANDS = [(0, 50), (50, 150), (150, 300), (300, 700), (700, 1000), (1000, 1500)]


def build_curve(sig=DMG_SIG, V=None):
    out = []
    for a, b in BANDS:
        A, B = cp_state(a, sig, V), cp_state(b, sig, V)
        ca, cb = current(a), current(b)
        row = dict(band=f'{a}-{b}', dice=b - a)
        for name, (pr, cm) in CALIBERS.items():
            dv = value(B['items'], pr, cm) - value(A['items'], pr, cm)
            dvc = value(cb['items'], pr, cm) - value(ca['items'], pr, cm)
            row[name] = dict(per_die=dv / (b - a), rate=dv / (b - a) / DICE_ANCHOR, cur_per_die=dvc / (b - a), cur_rate=dvc / (b - a) / DICE_ANCHOR)
        row.update(kills_cum=B['kills'], kills_band=B['kills'] - A['kills'], recov_cum=B['recov'], recov_band=B['recov'] - A['recov'],
                   refund_rate=(B['refund'] - A['refund']) / (b - a), cur_refund_rate=(cb['refund'] - ca['refund']) / (b - a),
                   dmg_cum=B['dmg'], sig_dmg_band=B['sig_d'] - A['sig_d'], cards_cum=B['card'], cur_cards_cum=cb['cards'],
                   cur_stage_sig_band=cb['stage_signets'] - ca['stage_signets'],
                   dmg_tier_per_die=(B['sig_d'] - A['sig_d']) * 5000 / (b - a), cur_stage_per_die=(cb['stage_signets'] - ca['stage_signets']) * 5000 / (b - a),
                   cum_rate=value(B['items'], *CALIBERS[M]) / b / DICE_ANCHOR, cur_cum_rate=value(cb['items'], *CALIBERS[M]) / b / DICE_ANCHOR)
        out.append(row)
    return out


curve = build_curve()
fine = []
prev, pc = cp_state(0), current(0)
for e in range(10, 1501, 10):
    s = cp_state(e); c = current(e)
    pr, cm = CALIBERS[M]
    fine.append(dict(e=e, rate=(value(s['items'], pr, cm) - value(prev['items'], pr, cm)) / 10 / DICE_ANCHOR,
                     cur_rate=(value(c['items'], pr, cm) - value(pc['items'], pr, cm)) / 10 / DICE_ANCHOR,
                     cum_rate=value(s['items'], pr, cm) / e / DICE_ANCHOR, cur_cum_rate=value(c['items'], pr, cm) / e / DICE_ANCHOR,
                     kills=s['kills'], dmg=s['dmg'], recov=s['recov']))
    prev, pc = s, c


def reach(metric, thr):
    pts = []
    for r in range(N):
        hit = next((c['External'] for c in cv['Checkpoints'] if c[metric][r] >= thr), None)
        pts.append(hit if hit is not None else 99999)
    pts.sort(); q = lambda p: pts[min(N - 1, int(p * N))]
    return dict(p10=q(0.1), p50=q(0.5), p90=q(0.9), never_by_1500=sum(1 for x in pts if x == 99999) / N)


def cur_ext_for_rolls(R):
    lo, hi = 0.0, 3000.0
    for _ in range(60):
        m = (lo + hi) / 2
        if current(m)['rolls'] < R: lo = m
        else: hi = m
    return hi


ach = [dict(kills=k, usd=u, dice=d, **reach('Kills', k)) for k, u, d in zip(ACH_K, ACH_USD, ACH_DICE)]
for a_, laps in zip(ach, [3, 5, 10, 20, 30, 50]):
    a_['cur_laps'] = laps; a_['cur_ext'] = cur_ext_for_rolls(laps * 24 / 3.5)
dmgreach = [dict(tier=i + 1, need=t, sig=g, card=c, **reach('Damage', t)) for i, (t, g, c) in enumerate(zip(DMG_T, DMG_SIG, DMG_CARD))]
for d, use in zip(dmgreach, [50, 150, 350, 700, 1500]): d['cur_use'] = use; d['cur_ext'] = cur_ext_for_rolls(use)
cur_stage_ext = [dict(need_use=n, item=i, qty=q, ext=cur_ext_for_rolls(n)) for n, i, q in STAGE]
piggy = [dict(sixes=k, **reach('Six', k)) for k in PIGGY]


# ---------- 4. 分玩家档 ----------
def tier_eval(t, pol):
    r = json.load(open(W + f"tier_{t['key']}_{pol}.json", encoding='utf-8'))
    F = r['Final']['Runs']; items = dict(r['Final']['ItemsMean'])
    sd = [dmg_rewards(x['Damage']) for x in F]
    items['52003'] = items.get('52003', 0) + st.mean(x[0] for x in sd)
    label = t['name'] if pol == 'none' else t['name'].split('（')[0] + ('·一般' if pol == 'random' else '·最优')
    out = dict(key=t['key'], name=label, policy=pol, usd=t['usd'], dice=t['dice'], spec=t['spec'], src=t['src'],
               kills=st.mean(x['Kills'] for x in F), dmg=st.mean(x['Damage'] for x in F), recov=st.mean(x['Recov'] for x in F),
               refunds=st.mean(x['Refunds'] for x in F), spec_used=st.mean(x['SpecUsed'] for x in F), six=st.mean(x['Six'] for x in F),
               signets=items['52003'], signets_dmg=st.mean(x[0] for x in sd), cards=st.mean(x[1] for x in sd),
               dmg_tier_avg=st.mean(sum(1 for th in DMG_T if x['Damage'] >= th) for x in F),
               tiers_reached=[sum(1 for x in F if x['Damage'] >= th) / len(F) for th in DMG_T],
               ach_unlocked=st.mean(sum(1 for k in ACH_K if x['Kills'] >= k) for x in F), coins=items.get('1202', 0), items=items)
    c = current(t['dice'], t['spec'])
    out['cur'] = dict(rolls=c['rolls'], refund=c['refund'], signets=c['items']['52003'], cards=c['cards'], coins=c['items']['1202'])
    for name, (pr, cm) in CALIBERS.items():
        v = value(items, pr, cm); vc = value(c['items'], pr, cm); v5 = value(items, pr, cm, 0.5)
        out[name] = dict(value=v, usd_value=v / 500, roi=(v / 500 / t['usd']) if t['usd'] else None, per_die_rate=v / t['dice'] / DICE_ANCHOR,
                         cur_value=vc, cur_usd=vc / 500, cur_roi=(vc / 500 / t['usd']) if t['usd'] else None, vs_cur=v / vc - 1,
                         half=dict(value=v5, usd=v5 / 500, roi=(v5 / 500 / t['usd']) if t['usd'] else None, cut_usd=(v - v5) / 500))
    return out


tiers = [tier_eval(t, pol) for t in TIERS for pol in t['policies']]


def tier_variant(t, pol, V):
    r = json.load(open(W + f"tier_{t['key']}_{pol}.json", encoding='utf-8'))
    F = r['Final']['Runs']; items = dict(r['Final']['ItemsMean'])
    sd = [dmg_rewards(x['Damage'], V['sig'], V['T'], V['card']) for x in F]
    items['52003'] = items.get('52003', 0) + st.mean(x[0] for x in sd)
    c = current(t['dice'], t['spec'])
    v = value(items, *CALIBERS[M]); vc = value(c['items'], *CALIBERS[M])
    return dict(signets=items['52003'], cards=st.mean(x[1] for x in sd), usd=v / 500, roi=(v / 500 / t['usd']) if t['usd'] else None, vs_cur=v / vc - 1)


variants = {}
for vn, V in [('v6', V6), ('v7', V7)]:
    variants[vn] = dict(def_=V, tiers=[dict(name=x['name'], **tier_variant(t, pol, V)) for t in TIERS for pol in t['policies']
                                       for x in [next(y for y in tiers if y['key'] == t['key'] and y['policy'] == pol)]],
                        curve=build_curve(V=V))
g = {t['policy']: t for t in tiers if t['key'] == 'big'}; gw = {t['policy']: t for t in tiers if t['key'] == 'whale'}
opt_gain = dict(big=g['greedy'][M]['value'] / g['random'][M]['value'] - 1, whale=gw['greedy'][M]['value'] / gw['random'][M]['value'] - 1,
                big_kills=g['greedy']['kills'] / g['random']['kills'] - 1, whale_kills=gw['greedy']['kills'] / gw['random']['kills'] - 1)

# ---------- 5. 校验（与 v0.1 发布数字对） ----------
val = {}
for n in ['validate_tol0_700', 'validate_tol001_700']:
    c = json.load(open(W + n + '.json', encoding='utf-8'))['Checkpoints'][0]
    val[n] = dict(kills=st.mean(c['Kills']), recov=st.mean(c['Recov']), attacks=st.mean(c['Attacks']), refund=st.mean(c['Refunds']),
                  coins=c['ItemsMean'].get('1202'), signets_kill=c['ItemsMean'].get('52003'), spec=c['ItemsMean'].get('9100002'))
val['v0.1_published'] = dict(kills=79.0, recov=23.7, attacks=834, refund=157.5, coins=15738 * (1 - 0.0268), signets_kill=18.5, spec=4.7)

# ---------- 6. 前期压平备选（照钓鱼「方案 A」）：伤害档 1 信物 4→2，挪到档 4（10→12），总量不变 ----------
SIG_A = [2, 6, 4, 12, 6]
curve_A = build_curve(SIG_A)

# ---------- 7. 两期合计（⑦） ----------
two = [dict(name=t['name'], usd2=t['usd'] * 2, dice2=t['dice'] * 2 + (1 if t['key'] == 'free' else 0), signets2=t['signets'] * 2, cards2=t['cards'] * 2,
            value2_usd=t[M]['value'] * 2 / 500, cur2_usd=t[M]['cur_value'] * 2 / 500, half2_usd=t[M]['half']['value'] * 2 / 500) for t in tiers]

res = dict(generated='2026-12-01',
           engine=dict(kind='真引擎：开发分支 MonsterMonopolyRules*.cs 源码直接编译链接（未改写玩法算法）',
                       commit=open('E:/X3Worktrees/mm-sim-20261201/src/SOURCE_COMMIT.txt').read().strip(),
                       runner='sim_src/SimRunner.cs（E:/X3Worktrees/mm-sim-20261201/sim/ 同文件）', tolerance=cv['Tolerance'], runs_curve=N, runs_tier=1000),
           validation=val, curve=curve, curve_flatA=curve_A, fine=fine, achievement=ach, damage_reach=dmgreach,
           current_stage_ext=cur_stage_ext, piggy=piggy, tiers=tiers, variants=variants, opt_gain=opt_gain, two_period=two,
           current_700={k: v for k, v in current(700).items()},
           coin_value_example=dict(coins=15318, official=coin_value(15318, P_OFF), v01=coin_value(15318, P_V01)))
json.dump(res, open('results/results.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ---------- 打印 ----------
print('校验', json.dumps(val, ensure_ascii=False))
print('现役700', {k: (round(v, 1) if isinstance(v, float) else v) for k, v in current(700).items() if k != 'items'})
print('代币15318价值', res['coin_value_example'])
for r in curve:
    print(r['band'], {k[:6]: (round(r[k]['rate'], 2), round(r[k]['cur_rate'], 2)) for k in CALIBERS}, 'kills', round(r['kills_cum'], 1), 'recov', round(r['recov_cum'], 1),
          'refund/骰', round(r['refund_rate'], 3), round(r['cur_refund_rate'], 3), 'dmg', round(r['dmg_cum']), 'cards', round(r['cards_cum'], 2), round(r['cur_cards_cum'], 2),
          'dmgsig/die', round(r['dmg_tier_per_die']), 'curstage/die', round(r['cur_stage_per_die']), 'cum', round(r['cum_rate'], 2), round(r['cur_cum_rate'], 2))
print('flatA', [(r['band'], round(r[M]['rate'], 2)) for r in curve_A])
for a_ in ach: print('ach', a_)
for d in dmgreach: print('dmg', d)
for p in piggy: print('piggy', p)
print('opt_gain', opt_gain)
for vn, v in variants.items():
    print(vn, [(x['name'], round(x['signets'], 1), round(x['cards'], 2), round(x['usd']), x['roi'] and round(x['roi'], 2), round(x['vs_cur'] * 100, 1)) for x in v['tiers']])
    print(vn, 'curve', [(r['band'], round(r[M]['rate'], 2), round(r[M]['cur_rate'], 2)) for r in v['curve']])
for t in tiers:
    m = t[M]
    print(t['name'], t['usd'], t['dice'], 'kills', round(t['kills'], 1), 'sig', round(t['signets'], 1), 'cards', round(t['cards'], 2), 'tier', round(t['dmg_tier_avg'], 2),
          'ach', round(t['ach_unlocked'], 2), 'val$', round(m['usd_value']), 'cur$', round(m['cur_usd']),
          'ROI', m['roi'] and round(m['roi'], 2), 'curROI', m['cur_roi'] and round(m['cur_roi'], 2), 'vs%', round(m['vs_cur'] * 100, 1), 'half', m['half']['roi'] and round(m['half']['roi'], 2),
          '| c1', t['官方价+代币1钻']['roi'] and round(t['官方价+代币1钻']['roi'], 2), '| v01', t['v0.1价本+代币1钻']['roi'] and round(t['v0.1价本+代币1钻']['roi'], 2),
          'curv01', t['v0.1价本+代币1钻']['cur_roi'] and round(t['v0.1价本+代币1钻']['cur_roi'], 2))
