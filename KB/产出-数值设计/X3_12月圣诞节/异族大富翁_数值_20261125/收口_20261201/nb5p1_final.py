# NB5a-一期档（12-01 用户：开发拆两期，一期不做踩格升级）：格子固定 1 级，数值取 NB5 的 Lv2（普通 8 / 高级 24 / 回血 7），Boss 血量分阶 → nb5p1.json
# 以下为 NB5 说明：NB4 + 伤害分层（普通 4/8/12 + 每类 1 个高级格 12/24/36，总伤害不变）+ 奖励只留三类（攻击 / 阶段 / 击杀；复活奖励删）→ nb5p1.json
# 两个子方案（7 档累计伤害奖交用户定）：NB5a 保留 7 档；NB5b 7 档并入阶段奖（模拟里去掉 7 档信物，价值由击杀信物回补）
# 由 nb_final.py 派生，规则 / 估值 / 路径完全相同
# 两套价值分布，都要求每条路径 ROI 对齐 ×0.8 档（±2%）：
#   NB  = 新结构 + 投骰池系数 f 回补
#   NB4 = 新结构 + 方案 4（投骰池 ×0.5，阶段代币 / 击杀信物 ×g 回补）
# 伤害档门槛按新结构伤害重定（让 7 档中位到达骰数和 ×0.8 一样），Boss 血量 ×2.15 让击杀节奏和 ×0.8 一样。
import json, subprocess, sys, statistics as st, copy
sys.stdout.reconfigure(encoding='utf-8')
exec(open('finalize.py', encoding='utf-8').read().split('\nout = dict(')[0])   # P, value, coin_value, current, dmg_rewards, market, PATHS, ACH_K
import nb_design as NBD
W = NBD.W; NB_SQ, NB_RUN = NBD.NB_SQ, NBD.NB_RUN
PARAM = dict(NBD.DEFAULT, hp_mult={1: 2.55, 2: 2.25, 3: 1.85}, skill_cd=12, rec_vals=[7], adv=1, atk_vals=[8], adv_vals=[24], hits=[], maxlv=1, revive_fixed=0)
TARGET_OFF = -0.008   # 中大额·一般对齐到 −0.3%，让小额 / 鲸鱼两头偏差居中
POOL08 = [('165905', 2, 2042), ('55100', 2, 1837), ('11002', 2, 1225), ('11003', 2, 959), ('19003', 1, 694), ('11004', 1, 513), ('55101', 1, 490), ('1002', 1272, 241)]
SIG08 = [3, 5, 3, 8, 5, 0, 8]; T_OLD = [300, 1000, 2200, 4400, 6300, 9500, 11100]; CARD = [0, 0, 2, 2, 2, 2, 0]
LIGHT = json.load(open('light.json', encoding='utf-8')); X08P = {r['key']: r for r in LIGHT['paths']['x08']}
X08_REACH = json.load(open('schemes.json', encoding='utf-8'))['x08_pace']['reach']


def run(a):
    r = subprocess.run(['dotnet'] + a, capture_output=True, text=True)
    if r.returncode: raise SystemExit(r.stderr[-800:])


def fixture(f=1.0, g=1.0, kill_only=False):
    d = NBD.build(PARAM)
    pool = [(i, q, int(w * f + 0.5)) for i, q, w in POOL08]; pool.append(('1202', 5, 10000 - sum(w for _, _, w in pool)))
    roll = {}
    for i, q, w in pool: roll[i] = roll.get(i, 0) + q * w / 10000
    for k in list(d['Rewards']):
        if k.startswith('R/'): d['Rewards'][k] = dict(roll)
        elif k.startswith('S/') and g != 1.0 and not kill_only: d['Rewards'][k] = {i: (round(q * g) if i == '1202' else q) for i, q in d['Rewards'][k].items()}
        elif k.startswith('K/') and g != 1.0: d['Rewards'][k] = {i: min(1.0, q * g) for i, q in d['Rewards'][k].items()}
    return d, pool


def curve(tag, fx):
    spec = dict(Fixture=fx, Runs=1000, MaxExternal=1500, Checkpoints=list(range(10, 1501, 10)), Tolerance=0.01, Seed=20261201)
    sp = W + f'runs/{tag}_curve.spec.json'; json.dump(spec, open(sp, 'w')); run([NB_RUN, sp, W + f'runs/{tag}_curve.json'])
    return json.load(open(W + f'runs/{tag}_curve.json', encoding='utf-8'))


def paths(tag, fx, V):
    res = {}
    for p in PATHS:
        ps = dict(Fixture=fx, Runs=1000, MaxExternal=p['dice'], Checkpoints=[p['dice']], Tolerance=0.01, SpecInitial=p['spec'], SpecPolicy=p['policy'], GreedyMinDamage=14, Seed=20261201)
        sp = W + f"runs/{tag}_path_{p['key']}.spec.json"; json.dump(ps, open(sp, 'w')); run([NB_RUN, sp, W + f"runs/{tag}_path_{p['key']}.json"])
        r = json.load(open(W + f"runs/{tag}_path_{p['key']}.json", encoding='utf-8')); F = r['Final']['Runs']; items = dict(r['Final']['ItemsMean'])
        dr = [dmg_rewards(x['Damage'], V) for x in F]; items['52003'] = items.get('52003', 0) + st.mean(x[0] for x in dr)
        v = value(items) / 500; vc = value(current(p['dice'], p['spec'])['items']) / 500
        res[p['key']] = dict(name=p['name'], usd=p['usd'], value_usd=v, roi=v / p['usd'] if p['usd'] else None, vs_cur=v / vc - 1,
                             vs_x08=v / X08P[p['key']]['value_usd'] - 1, kills=st.mean(x['Kills'] for x in F), recov=st.mean(x['Recov'] for x in F),
                             signets=items['52003'], cards=st.mean(x[1] for x in dr), coins=items.get('1202', 0), market_cards=market(items.get('1202', 0))['card_first_cards'])
    return res


def total1500(tag, fx, V):
    out = W + f'runs/{tag}_sq.json'; run([NB_SQ, fx, '1000', '1500', '20261201', out])
    R = json.load(open(out, encoding='utf-8')); cv = json.load(open(W + f'runs/{tag}_curve.json', encoding='utf-8'))
    c1500 = next(c for c in cv['Checkpoints'] if c['External'] == 1500); items = dict(c1500['ItemsMean'])
    tier = st.mean(dmg_rewards(x, V)[0] for x in c1500['Damage']); items['52003'] = items.get('52003', 0) + tier
    return R, value(items) / 1500 / 500, tier


ONLY = sys.argv[1:]   # 例：python nb_final.py NB4   只重跑某套，门槛复用 nb.json
PREV = json.load(open('nb5p1.json', encoding='utf-8')) if ONLY else None
# ---- 第 1 遍：f=1，定伤害档门槛 ----
if ONLY:
    T_NEW = PREV['T_new']
else:
  d, _ = fixture(); fx1 = W + 'x3_nb5p1_f1.json'; json.dump(d, open(fx1, 'w', encoding='utf-8'), ensure_ascii=False)
  cv1 = curve('nb5p1_f1', fx1)
  # 门槛 = 旧门槛 × 「同一外部骰数下 新/旧 平均累计伤害」之比（保持门槛相对玩家伤害分布的位置不变），取整到 50
  cv_old = json.load(open(W + 'runs/final_x08_curve.json', encoding='utf-8'))
  T_NEW = []
  for t, e in zip(T_OLD, X08_REACH):
      cn = next(c for c in cv1['Checkpoints'] if c['External'] == e); co = next(c for c in cv_old['Checkpoints'] if c['External'] == e)
      T_NEW.append(int(round(t * st.mean(cn['Damage']) / st.mean(co['Damage']) / 50.0)) * 50)
  print('T_NEW', T_NEW, flush=True)
  V = dict(T=T_NEW, sig=SIG08, card=CARD)
  p1 = paths('nb5p1_f1', fx1, V)
  print('f=1 vs x08', {k: round(v['vs_x08'] * 100, 1) for k, v in p1.items()}, flush=True)


V = dict(T=T_NEW, sig=SIG08, card=CARD)


def solve(build_kw_fn, lo, hi, tag):
    """对 中大额·一般 路径二分，让它和 ×0.8 对齐；再看其它路径误差"""
    for _ in range(9):
        mid = (lo + hi) / 2; d_, _ = build_kw_fn(mid); fx_ = W + f'x3_{tag}_probe.json'; json.dump(d_, open(fx_, 'w', encoding='utf-8'), ensure_ascii=False)
        ps = dict(Fixture=fx_, Runs=1000, MaxExternal=805, Checkpoints=[805], Tolerance=0.01, SpecInitial=1, SpecPolicy='random', GreedyMinDamage=14, Seed=20261201)
        sp = W + f'runs/{tag}_probe.spec.json'; json.dump(ps, open(sp, 'w')); run([NB_RUN, sp, W + f'runs/{tag}_probe.json'])
        r = json.load(open(W + f'runs/{tag}_probe.json', encoding='utf-8')); items = dict(r['Final']['ItemsMean'])
        items['52003'] = items.get('52003', 0) + st.mean(dmg_rewards(x['Damage'], V)[0] for x in r['Final']['Runs'])
        dv = value(items) / 500 / X08P['midgen']['value_usd'] - 1 - TARGET_OFF
        increasing = build_kw_fn.__name__ != 'dummy'
        if dv > 0: hi = mid
        else: lo = mid
    return round((lo + hi) / 2, 3)


out = dict(param={k: v for k, v in PARAM.items() if k != 'hp_mult'}, hp_mult=PARAM['hp_mult'], T_new=T_NEW, x08_reach=X08_REACH)
# 一期：投骰池 ×0.5 时免费 +2.8% / 小额 +2.4% 超差（击杀信物前置偏多），改为 ×0.7，挪得少一点
PLAN = [('P1', lambda x: fixture(f=0.7, g=x, kill_only=True), 1.0, 6.0)]
VA = dict(T=T_NEW, sig=SIG08, card=CARD); VB = dict(T=T_NEW, sig=[0] * 7, card=CARD)   # b：7 档信物并入阶段奖（这里去掉，价值由击杀信物回补）
if ONLY: out = {k: v for k, v in PREV.items() if k not in ONLY}
for key, fn, lo, hi in PLAN:
    if ONLY and key not in ONLY: continue
    V = VB if key == 'NB5b' else VA
    par = hi if lo is None else solve(fn, lo, hi, 'nb5p1_' + key)   # NB 不解：f=1 时六条路径已在 ±2% 内
    d, pool = fn(par); fx = W + f'x3_nb5p1_{key}.json'; json.dump(d, open(fx, 'w', encoding='utf-8'), ensure_ascii=False)
    cv = curve('nb5p1_' + key, fx); ps = paths('nb5p1_' + key, fx, V); R, tot, tier = total1500('nb5p1_' + key, fx, V)
    # 分阶段
    CP = {c['External']: c for c in cv['Checkpoints']}
    def state(e):
        if e == 0: return dict(items={}, cards=0)
        c = CP[e]; it = dict(c['ItemsMean']); dr = [dmg_rewards(x, V) for x in c['Damage']]
        it['52003'] = it.get('52003', 0) + st.mean(x[0] for x in dr); return dict(items=it, cards=st.mean(x[1] for x in dr), kills=st.mean(c['Kills']), recov=st.mean(c['Recov']))
    bands = []
    for a, b in [(0, 50), (50, 150), (150, 300), (300, 700), (700, 1000), (1000, 1500)]:
        A, B = state(a), state(b); ca, cb = current(a), current(b)
        bands.append(dict(band=f'{a}-{b}', rate=(value(B['items']) - value(A['items'])) / (b - a) / 500, cur_rate=(value(cb['items']) - value(ca['items'])) / (b - a) / 500,
                          cum_signets=B['items'].get('52003', 0), cum_cards=B['cards'], kills=B['kills'], recov=B['recov']))
    N = 1000
    reach = [sorted(next((c['External'] for c in cv['Checkpoints'] if c['Damage'][r] >= t), 99999) for r in range(N))[N // 2] for t in T_NEW]
    # 每格价值（同 squares.py 口径）
    E = R['Externals']; n = R['Runs']
    allc = sum(dd.get('item:1202', 0) for dd in R['Sources'].values()) + R['Pool'].get('1202', 0) + R['Revive'].get('1202', 0)
    px = coin_value(allc / n) / (allc / n)
    def vv(it): return (sum(q * P[i] for i, q in it.items() if i in P and i != '1202') + it.get('1202', 0) * px) / E / 500
    rows = {}
    for k, dd in R['Sources'].items():
        it = {kk[5:]: x for kk, x in dd.items() if kk.startswith('item:')}; share = dd.get('dmg', 0) / R['Damage']
        v_ = vv(it) + tier * n * share * P['52003'] / E / 500
        rows[k] = dict(land=dd.get('land', 0) / E, per_dice=v_, per_land=(v_ / (dd['land'] / E)) if dd.get('land') else None,
                       dmg_per_land=(dd.get('dmg', 0) / dd['land']) if dd.get('land') else None, lvl=(R['LevelSum'][k] / dd['land']) if dd.get('land') else None)
    out[key] = dict(par=par, pool=pool, total=tot, pool_per_dice=vv(R['Pool']), revive_per_dice=vv(R['Revive']), rows=rows, paths=ps, bands=bands, reach=reach,
                    boss=R['Boss'], deaths800=None, kills_per_ext=R['Kills'] / E, recov_per_ext=R['Recovs'] / E, rolls_per_ext=R['Rolls'] / E, dmg_per_ext=R['Damage'] / E,
                    types={str(i): d['Config']['Squares'][str(i)]['Type'] for i in d['Config']['BoardSquareIDs']}, order=d['Config']['BoardSquareIDs'],
                    stage_range=sorted({v_['1202'] for k_, v_ in d['Rewards'].items() if k_.startswith('S/')}), kill_p=d['Rewards']['K/21780001']['52003'],
                    monsters={k_: dict(hp=m['Health'], lv=m['Level']) for k_, m in d['Config']['Monsters'].items()},
                    adv_ids=list(NBD.ADV_IDS), level_land={k_: v_ / E for k_, v_ in R['LevelLand'].items()}, passes_per_ext=R['Sources']['pass']['dmg'] / 6 / E,
                    vals={str(i): d['Config']['Squares'][str(i)]['Effects'][0]['Values'] if d['Config']['Squares'][str(i)]['Effects'] else [] for i in d['Config']['BoardSquareIDs']})
    print(key, 'par', par, 'total', round(tot, 3), {k: (round(v['vs_x08'] * 100, 1), v['roi'] and round(v['roi'], 2)) for k, v in ps.items()}, 'reach', reach, flush=True)
# 旧结构（×0.8）每只 Boss 对照
if not ONLY or 'old_boss' not in out:
  subprocess.run(['dotnet', NB_SQ, W + 'x3_x08.json', '1000', '1500', '20261201', W + 'runs/nb_oldboss.json'], check=True, capture_output=True)
  out['old_boss'] = json.load(open(W + 'runs/nb_oldboss.json', encoding='utf-8'))['Boss']
json.dump(out, open('nb5p1.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('done')
