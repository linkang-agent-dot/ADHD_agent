# 表 0c 空格补收益：4 个方案（都在 ×0.8 基础上），真引擎重跑 → schemes.json
# 12-01 第 2 版：给法改为参照 P2 原版异族大富翁（活动 21127704，28 格），不再参照 X3 航海。
#   原版格子落下本身不发奖（evidence/p2/.../hmonstermonopoly/quare_effect.go 全文无发奖），奖励只来自
#   rolldice.go:211 每投掉落（monster_reward.go:24 DropNomal）/ :214 阶段奖（monster_reward.go:41）/ :220 击杀奖（monster_reward.go:90）/ piece.go 复活奖。
#   所以方案 1、2 的「落格奖励」用原版最接近的两种来源：每投掉落（= 投骰池）和复活奖励（= 复活代币 D 行）。
# 跑法：先用原样投骰池跑一遍，反解补差系数，让 0~1,500 骰平均每骰总价值回到 ×0.8；再用最终夹具跑
#   格子 runner（每格单次价值）+ SimRunner2 曲线（击杀 / 复活 / 伤害档到达点）+ 免费 / 小额 / 中大额·一般 三条路径。
# 落格奖励：开发引擎没有「格子给道具」，用 SimRunner2 / SquareRunner 的 SquareRewards 外挂模拟（落格后按格子 ID 发奖，不影响战斗、不消耗随机数）
import json, copy, subprocess, sys, statistics as st
sys.stdout.reconfigure(encoding='utf-8')
src = open('finalize.py', encoding='utf-8').read().split('\nout = dict(')[0]
exec(src)   # P, coin_value, value, current, dmg_rewards, PATHS, ACH_K
W = 'E:/X3Worktrees/mm-sim-20261201/'
SIM2 = W + 'build/binsim2/MonsterMonopoly.Sim2.dll'; SQ = W + 'build/binsq/MonsterMonopoly.SquareSim.dll'
BASE = json.load(open(W + 'x3_x08.json', encoding='utf-8'))
POOL08 = [('165905', 2, 2042), ('55100', 2, 1837), ('11002', 2, 1225), ('11003', 2, 959), ('19003', 1, 694), ('11004', 1, 513), ('55101', 1, 490), ('1002', 1272, 241)]
SIG08 = [3, 5, 3, 8, 5, 0, 8]; T = [300, 1000, 2200, 4400, 6300, 9500, 11100]; CARD = [0, 0, 2, 2, 2, 2, 0]
TARGET = json.load(open('squares.json', encoding='utf-8'))['x08']['total']
ID = dict(magic=21527322, rec_big=21527333, rec_s1=21527335, rec_s2=21527336, rec_sp=21527339, up_if=21527342, up_w=21527343, up_r1=21527346, up_r2=21527347)
EMPTY = list(ID.values())

SCHEMES = {
    's1': dict(name='方案 1 挪价值：9 个空格都挂落格奖励', rewards={
        ID['rec_s1']: 'D/21242184', ID['rec_s2']: 'D/21242184', ID['rec_big']: 'D/21242185', ID['rec_sp']: 'D/21242186',   # 回血类 → 原版复活奖励
        ID['magic']: ('POOL', 1), ID['up_if']: ('POOL', 1), ID['up_w']: ('POOL', 1), ID['up_r1']: ('POOL', 1), ID['up_r2']: ('POOL', 1)}),  # 其余 → 再掉一次投骰池
    's2': dict(name='方案 2 少空格：2 个「升级回血格」改成奖励格', convert=[ID['up_r1'], ID['up_r2']], rewards={
        ID['up_r1']: ('POOL', 2), ID['up_r2']: ('POOL', 2)}),
    's3': dict(name='方案 3 只改配置：空格落点权重 100→50', weights={k: 50 for k in EMPTY}),
    's4': dict(name='方案 4 只改配置：回到原版价值结构（投骰池减半，挪到阶段代币和击杀信物）', pool_fixed=0.5),
}


def fixture(sc, f, g=1.0):
    """f = 投骰池 8 样东西的权重系数（空出的权重给代币 ×5）；g = 阶段代币 / 击杀信物的放大系数（只有方案 4 用）"""
    d = copy.deepcopy(BASE)
    pool = [(i, q, int(w * f + 0.5)) for i, q, w in POOL08]; pool.append(('1202', 5, 10000 - sum(w for _, _, w in pool)))
    roll = {}
    for i, q, w in pool: roll[i] = roll.get(i, 0) + q * w / 10000
    for k in list(d['Rewards']):
        if k.startswith('R/'): d['Rewards'][k] = dict(roll)
        elif k.startswith('S/') and g != 1.0: d['Rewards'][k] = {i: (q * g if i == '1202' else q) for i, q in d['Rewards'][k].items()}
        elif k.startswith('K/') and g != 1.0: d['Rewards'][k] = {i: q * g for i, q in d['Rewards'][k].items()}
    sqr = {}
    for sid, spec in sc.get('rewards', {}).items():
        if isinstance(spec, tuple):   # ('POOL', m) = 落格再掉 m 次投骰池
            key = f'SQ/POOLx{spec[1]}'; d['Rewards'][key] = {i: q * spec[1] for i, q in roll.items()}
        else: key = spec              # 直接引用已有奖励行（复活 D 行）
        sqr[str(sid)] = key
    if sqr: d['SquareRewards'] = sqr
    for sid in sc.get('convert', []):   # 纯奖励格：引擎没有这个类型，用「无效果的升级格」占位（落上去战斗上什么都不发生）
        d['Config']['Squares'][str(sid)]['Effects'] = []
    for sid, w in sc.get('weights', {}).items():
        q = d['Config']['Squares'][str(sid)]; q['WeightLevel'] = [w] * len(q['WeightLevel'])
    return d, pool


def run(args):
    r = subprocess.run(['dotnet'] + args, capture_output=True, text=True)
    if r.returncode: raise SystemExit(r.stderr[-800:])
    return r.stdout.strip()


def sq_items(path):
    R = json.load(open(path, encoding='utf-8')); src_it = {}; items = {}
    for d in R['Sources'].values():
        for k, v in d.items():
            if k.startswith('item:'): items[k[5:]] = items.get(k[5:], 0) + v
    for k, v in list(R['Pool'].items()) + list(R['Revive'].items()): items[k] = items.get(k, 0) + v
    return R, items


def per_dice(R, items, tier_sig):
    E = R['Externals']; n = R['Runs']; c = items.get('1202', 0) / n
    px = coin_value(c) / c
    v = sum(q * P[i] for i, q in items.items() if i in P and i != '1202') + items.get('1202', 0) * px + tier_sig * n * P['52003']
    return v / E / 500, px


def stage_kill_items(R):
    """伤害来源（骰面 / 起点 / 各格）分到的阶段 + 击杀道具（不含落格奖励）"""
    it = {}
    for k, d in R['Sources'].items():
        for kk, v in d.items():
            if kk.startswith('item:'): it[kk[5:]] = it.get(kk[5:], 0) + v
    return it


out = {}
V = dict(T=T, sig=SIG08, card=CARD)
for key, sc in SCHEMES.items():
    tag = 'sc2_' + key
    d, _ = fixture(sc, sc.get('pool_fixed', 1.0)); json.dump(d, open(W + f'x3_{tag}_f1.json', 'w', encoding='utf-8'), ensure_ascii=False)
    run([SQ, W + f'x3_{tag}_f1.json', '1000', '1500', '20261201', W + f'runs/{tag}_f1_sq.json'])
    spec = dict(Fixture=W + f'x3_{tag}_f1.json', Runs=1000, MaxExternal=1500, Checkpoints=list(range(10, 1501, 10)), Tolerance=0.01, Seed=20261201)
    json.dump(spec, open(W + f'runs/{tag}_f1_curve.spec.json', 'w'))
    run([SIM2, W + f'runs/{tag}_f1_curve.spec.json', W + f'runs/{tag}_f1_curve.json'])
    cv = json.load(open(W + f'runs/{tag}_f1_curve.json', encoding='utf-8'))
    tier_sig = st.mean(dmg_rewards(x, V)[0] for x in next(c for c in cv['Checkpoints'] if c['External'] == 1500)['Damage'])
    R1, it1 = sq_items(W + f'runs/{tag}_f1_sq.json'); rolls = R1['Rolls']
    Wsum = sum(w for _, _, w in POOL08); base_f = sc.get('pool_fixed', 1.0)
    # 落格「再掉投骰池」的次数（随 f 一起缩放）
    pool_mult_land = 0.0
    for sid, spec_ in sc.get('rewards', {}).items():
        if isinstance(spec_, tuple): pool_mult_land += R1['Sources'][str(sid)]['land'] * spec_[1]
    if 'pool_fixed' not in sc:
        def total_at(f):   # 投骰池（含落格再掉）按 f 线性缩放；代币补位 5 × (10000 − Wsum·f)/10000
            it = dict(it1); draws = rolls + pool_mult_land
            for i, q, w in POOL08:
                it[i] = it.get(i, 0) - q * w * base_f / 10000 * draws + q * w * f / 10000 * draws
            it['1202'] = it.get('1202', 0) - 5 * (10000 - Wsum * base_f) / 10000 * draws + 5 * (10000 - Wsum * f) / 10000 * draws
            return per_dice(R1, it, tier_sig)[0]
        lo, hi = 0.0, 1.6
        for _ in range(60):
            mid = (lo + hi) / 2
            if total_at(mid) > TARGET: hi = mid
            else: lo = mid
        f, g = round((lo + hi) / 2, 3), 1.0
    else:
        skit = stage_kill_items(R1)
        def total_at(g):   # 阶段代币 + 击杀信物 ×g（伤害档信物不动）
            it = dict(it1)
            it['1202'] = it.get('1202', 0) + skit.get('1202', 0) * (g - 1); it['52003'] = it.get('52003', 0) + skit.get('52003', 0) * (g - 1)
            return per_dice(R1, it, tier_sig)[0]
        lo, hi = 1.0, 6.0
        for _ in range(60):
            mid = (lo + hi) / 2
            if total_at(mid) > TARGET: hi = mid
            else: lo = mid
        f, g = base_f, round((lo + hi) / 2, 3)
    d, pool = fixture(sc, f, g); fxp = W + f'x3_{tag}.json'; json.dump(d, open(fxp, 'w', encoding='utf-8'), ensure_ascii=False)
    run([SQ, fxp, '1000', '1500', '20261201', W + f'runs/{tag}_sq.json'])
    spec['Fixture'] = fxp; json.dump(spec, open(W + f'runs/{tag}_curve.spec.json', 'w'))
    run([SIM2, W + f'runs/{tag}_curve.spec.json', W + f'runs/{tag}_curve.json'])
    R2, it2 = sq_items(W + f'runs/{tag}_sq.json'); tot, px = per_dice(R2, it2, tier_sig)
    E = R2['Externals']; rows = {}
    for k, dd in R2['Sources'].items():
        its = {kk[5:]: vv for kk, vv in dd.items() if kk.startswith('item:')}
        share = dd.get('dmg', 0) / R2['Damage']
        v = (sum(q * P[i] for i, q in its.items() if i in P and i != '1202') + its.get('1202', 0) * px) / E / 500 + tier_sig * R2['Runs'] * share * P['52003'] / E / 500
        rows[k] = dict(land=dd.get('land', 0) / E, per_dice=v, per_land=(v / (dd['land'] / E)) if dd.get('land') else None,
                       dmg_per_land=(dd.get('dmg', 0) / dd['land']) if dd.get('land') else None)
    pool_v = (sum(q * P[i] for i, q in R2['Pool'].items() if i in P and i != '1202') + R2['Pool'].get('1202', 0) * px) / E / 500
    cv = json.load(open(W + f'runs/{tag}_curve.json', encoding='utf-8')); N = 1000
    def reach(thr): return sorted(next((c['External'] for c in cv['Checkpoints'] if c['Damage'][r] >= thr), 99999) for r in range(N))[N // 2]
    def at(e, m): c = next(c for c in cv['Checkpoints'] if c['External'] == e); return st.mean(c[m])
    pace = dict(kills805=at(800, 'Kills'), recov805=at(800, 'Recov'), kills1500=at(1500, 'Kills'), recov1500=at(1500, 'Recov'),
                dmg1500=at(1500, 'Damage'), reach=[reach(t) for t in T],
                ach=[sorted(next((c['External'] for c in cv['Checkpoints'] if c['Kills'][r] >= k), 99999) for r in range(N))[N // 2] for k in ACH_K])
    paths = {}
    for p in [x for x in PATHS if x['key'] in ('free', 'small', 'midgen')]:
        ps = dict(Fixture=fxp, Runs=1000, MaxExternal=p['dice'], Checkpoints=[p['dice']], Tolerance=0.01, SpecInitial=p['spec'], SpecPolicy=p['policy'],
                  GreedyMinDamage=14, Seed=20261201)
        json.dump(ps, open(W + f"runs/{tag}_path_{p['key']}.spec.json", 'w'))
        run([SIM2, W + f"runs/{tag}_path_{p['key']}.spec.json", W + f"runs/{tag}_path_{p['key']}.json"])
        r = json.load(open(W + f"runs/{tag}_path_{p['key']}.json", encoding='utf-8')); Fr = r['Final']['Runs']; items = dict(r['Final']['ItemsMean'])
        items['52003'] = items.get('52003', 0) + st.mean(dmg_rewards(x['Damage'], V)[0] for x in Fr)
        vv = value(items) / 500; vc = value(current(p['dice'], p['spec'])['items']) / 500
        paths[p['key']] = dict(value_usd=vv, roi=vv / p['usd'] if p['usd'] else None, vs_cur=vv / vc - 1,
                               kills=st.mean(x['Kills'] for x in Fr), recov=st.mean(x['Recov'] for x in Fr), signets=items['52003'], coins=items.get('1202', 0))
    s_vals = sorted({round(v_['1202']) for k_, v_ in d['Rewards'].items() if k_.startswith('S/')}) if g != 1.0 else None
    out[key] = dict(name=sc['name'], f=f, g=g, pool=pool, total=tot, target=TARGET, pool_per_dice=pool_v, rows=rows, pace=pace, paths=paths,
                    rewards={str(s_): (list(v_) if isinstance(v_, tuple) else v_) for s_, v_ in sc.get('rewards', {}).items()},
                    convert=sc.get('convert', []), weights=sc.get('weights', {}),
                    kill_p=(d['Rewards']['K/21780001']['52003'] if g != 1.0 else None), stage_range=(s_vals[0], s_vals[-1]) if s_vals else None)
    print(key, 'f', f, 'g', g, 'total', round(tot, 4), 'target', round(TARGET, 4), 'pool', round(pool_v, 3),
          'pace', {k: (round(v, 1) if isinstance(v, float) else v) for k, v in pace.items()},
          {k: (round(v['roi'], 2) if v['roi'] else round(v['value_usd'])) for k, v in paths.items()}, flush=True)

cv = json.load(open(W + 'runs/final_x08_curve.json', encoding='utf-8')); N = 1000
def at(e, m): c = next(c for c in cv['Checkpoints'] if c['External'] == e); return st.mean(c[m])
def reach(thr): return sorted(next((c['External'] for c in cv['Checkpoints'] if c['Damage'][r] >= thr), 99999) for r in range(N))[N // 2]
out['x08_pace'] = dict(kills805=at(800, 'Kills'), recov805=at(800, 'Recov'), kills1500=at(1500, 'Kills'), recov1500=at(1500, 'Recov'), dmg1500=at(1500, 'Damage'),
                       reach=[reach(t) for t in T], ach=[sorted(next((c['External'] for c in cv['Checkpoints'] if c['Kills'][r] >= k), 99999) for r in range(N))[N // 2] for k in ACH_K])
json.dump(out, open('schemes.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('x08 pace', out['x08_pace'])
