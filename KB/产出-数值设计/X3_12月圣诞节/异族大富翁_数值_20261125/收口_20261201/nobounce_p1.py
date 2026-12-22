# 异族大富翁一期 · 无返骰重构（12-10 用户：「不做骰子返骰子这种循环」→ 重构数值，不是代码拦截）
# 在 nb5p1（12-01 一期定稿）基础上：
#   ① 去掉所有局内返骰：击杀返骰 KillDice 清空、阶段第 4 段指定骰 9100002 删除
#   ② Boss 血量 ×h：让「每外部骰击杀数」回到一期定稿（成就礼包按击杀解锁、击杀信物节奏不变）
#   ③ 7 档伤害门槛按新伤害曲线重定：中位到达外部骰仍是 40/130/280/560/790/1190/1390
#   ④ 击杀信物概率 g 二分：中大额·一般对齐 ×0.8 档（同 12-01 的 TARGET_OFF），其余五条路径看偏差
# 依赖：先跑 ../模拟_20261201/make_fixture.py 与 run_light.make(0.8) 生成 x3_x08.json；
#   引擎 = E:/X3Worktrees/mm-sim-20261201/build/binsim（sim_src + 规则 cb1b8d19b8f，12-10 重建，见 README「无返骰重构」）
# 用法：python -X utf8 nobounce_p1.py validate   → 复现 nb5p1 P1，确认重建的模拟器和 12-01 一致
#       python -X utf8 nobounce_p1.py run        → 无返骰重构，写 nobounce_p1.json
import json, subprocess, sys, statistics as st, copy
sys.stdout.reconfigure(encoding='utf-8')
exec(open('finalize.py', encoding='utf-8').read().split('\nout = dict(')[0])   # P, value, coin_value, current, dmg_rewards, market, PATHS
import nb_design as NBD
W = NBD.W; RUN = W + 'build/binsim/MonsterMonopoly.Sim.dll'
NB = json.load(open('nb5p1.json', encoding='utf-8')); P1 = NB['P1']
PARAM = dict(NBD.DEFAULT, hp_mult={1: 2.55, 2: 2.25, 3: 1.85}, skill_cd=12, rec_vals=[7], adv=1, atk_vals=[8], adv_vals=[24], hits=[], maxlv=1, revive_fixed=0)
POOL08 = [('165905', 2, 2042), ('55100', 2, 1837), ('11002', 2, 1225), ('11003', 2, 959), ('19003', 1, 694), ('11004', 1, 513), ('55101', 1, 490), ('1002', 1272, 241)]
SIG08 = [3, 5, 3, 8, 5, 0, 8]; CARD = [0, 0, 2, 2, 2, 2, 0]; TARGET_OFF = -0.008
X08P = {r['key']: r for r in json.load(open('light.json', encoding='utf-8'))['paths']['x08']}
REACH = P1['reach']


def run(a):
    r = subprocess.run(['dotnet'] + a, capture_output=True, text=True)
    if r.returncode: raise SystemExit(r.stderr[-800:])


def fixture(g, h=1.0, nobounce=False, f=0.7):
    p = copy.deepcopy(PARAM); p['hp_mult'] = {k: v * h for k, v in PARAM['hp_mult'].items()}
    d = NBD.build(p)
    pool = [(i, q, int(w * f + 0.5)) for i, q, w in POOL08]; pool.append(('1202', 5, 10000 - sum(w for _, _, w in pool)))
    roll = {}
    for i, q, w in pool: roll[i] = roll.get(i, 0) + q * w / 10000
    for k in list(d['Rewards']):
        if k.startswith('R/'): d['Rewards'][k] = dict(roll)
        elif k.startswith('K/'): d['Rewards'][k] = {i: min(1.0, q * g) for i, q in d['Rewards'][k].items()}
        elif k.startswith('S/') and nobounce: d['Rewards'][k] = {i: q for i, q in d['Rewards'][k].items() if i != '9100002'}
    if nobounce: d['KillDice'] = {}
    return d, pool


def save(d, tag):
    fx = W + f'x3_{tag}.json'; json.dump(d, open(fx, 'w', encoding='utf-8'), ensure_ascii=False); return fx


def curve(tag, fx, ext=1500):
    spec = dict(Fixture=fx, Runs=1000, MaxExternal=ext, Checkpoints=list(range(10, ext + 1, 10)), Tolerance=0.01, Seed=20261201)
    sp = W + f'runs/{tag}_curve.spec.json'; json.dump(spec, open(sp, 'w')); run([RUN, sp, W + f'runs/{tag}_curve.json'])
    return json.load(open(W + f'runs/{tag}_curve.json', encoding='utf-8'))


def one_path(tag, fx, p, V):
    ps = dict(Fixture=fx, Runs=1000, MaxExternal=p['dice'], Checkpoints=[p['dice']], Tolerance=0.01, SpecInitial=p['spec'], SpecPolicy=p['policy'], GreedyMinDamage=14, Seed=20261201)
    sp = W + f"runs/{tag}_path_{p['key']}.spec.json"; json.dump(ps, open(sp, 'w')); run([RUN, sp, W + f"runs/{tag}_path_{p['key']}.json"])
    r = json.load(open(W + f"runs/{tag}_path_{p['key']}.json", encoding='utf-8')); F = r['Final']['Runs']; items = dict(r['Final']['ItemsMean'])
    dr = [dmg_rewards(x['Damage'], V) for x in F]; items['52003'] = items.get('52003', 0) + st.mean(x[0] for x in dr)
    v = value(items) / 500
    return dict(name=p['name'], usd=p['usd'], value_usd=v, roi=v / p['usd'] if p['usd'] else None, vs_x08=v / X08P[p['key']]['value_usd'] - 1,
                vs_p1=v / P1['paths'][p['key']]['value_usd'] - 1, kills=st.mean(x['Kills'] for x in F), recov=st.mean(x['Recov'] for x in F),
                refunds=st.mean(x['Refunds'] for x in F), signets=items['52003'], cards=st.mean(x[1] for x in dr), coins=items.get('1202', 0))


def paths(tag, fx, V, only=None):
    return {p['key']: one_path(tag, fx, p, V) for p in PATHS if not only or p['key'] in only}


def per_ext(cv, e):
    c = next(c for c in cv['Checkpoints'] if c['External'] == e)
    return st.mean(c['Kills']) / e, st.mean(c['Damage']) / e


def show(name, ps):
    print(name, {k: (round(v['value_usd'], 1), f"{v['vs_x08'] * 100:+.1f}%", round(v['kills'], 1)) for k, v in ps.items()}, flush=True)


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'run'
    V0 = dict(T=NB['T_new'], sig=SIG08, card=CARD)
    if mode == 'validate':
        fx = save(fixture(P1['par'])[0], 'nbv_p1')
        ps = paths('nbv_p1', fx, V0); show('复现 P1', ps)
        print('vs 12-01 定稿', {k: f"{v['vs_p1'] * 100:+.2f}%" for k, v in ps.items()})
        sys.exit(0)
    out = dict(base_par=P1['par'], base_T=NB['T_new'], reach_target=REACH)
    # 基线曲线（含返骰）：每外部骰击杀 / 伤害
    cv0 = curve('nbv_base', save(fixture(P1['par'])[0], 'nbv_base'))
    k0, d0 = per_ext(cv0, 800); print('含返骰 每外部骰 击杀/伤害', round(k0, 4), round(d0, 2), flush=True)
    # ② 二分 Boss 血量系数 h，让无返骰时每外部骰击杀 = 基线
    lo, hi = 0.6, 1.0
    for _ in range(7):
        h = (lo + hi) / 2; k, _ = per_ext(curve('nbv_h', save(fixture(P1['par'], h, True)[0], 'nbv_h'), 800), 800)
        if k > k0: lo = h
        else: hi = h
    h = round((lo + hi) / 2, 3); out['h'] = h
    cvh = curve('nbv_nb', save(fixture(P1['par'], h, True)[0], 'nbv_nb'))
    k1, d1 = per_ext(cvh, 800); print('h', h, '无返骰 每外部骰 击杀/伤害', round(k1, 4), round(d1, 2), flush=True)
    # ③ 门槛：同一外部骰数下 新/旧 平均累计伤害之比
    T = []
    for t, e in zip(NB['T_new'], REACH):
        cn = next(c for c in cvh['Checkpoints'] if c['External'] == e); co = next(c for c in cv0['Checkpoints'] if c['External'] == e)
        T.append(int(round(t * st.mean(cn['Damage']) / st.mean(co['Damage']) / 50.0)) * 50)
    V = dict(T=T, sig=SIG08, card=CARD); out['T'] = T; print('T', T, flush=True)
    N = 1000
    out['reach'] = [sorted(next((c['External'] for c in cvh['Checkpoints'] if c['Damage'][r] >= t), 99999) for r in range(N))[N // 2] for t in T]
    print('reach', out['reach'], flush=True)
    # 不补偿时各路径（看去掉返骰少了多少）
    ps_raw = paths('nbv_raw', save(fixture(P1['par'], h, True)[0], 'nbv_raw'), V); show('无返骰·未补偿', ps_raw); out['raw'] = ps_raw
    # ④ 二分击杀信物系数 g（上限：概率 ≤ 100%）
    mid = next(p for p in PATHS if p['key'] == 'midgen')
    lo, hi = P1['par'], P1['par'] * 3
    for _ in range(9):
        g = (lo + hi) / 2; r = one_path('nbv_probe', save(fixture(g, h, True)[0], 'nbv_probe'), mid, V)
        if r['vs_x08'] - TARGET_OFF > 0: hi = g
        else: lo = g
    g = round((lo + hi) / 2, 3); d, pool = fixture(g, h, True); fx = save(d, 'nbv_final')
    ps = paths('nbv_final', fx, V); show('无返骰·补偿后', ps)
    out.update(g=g, kill_p=d['Rewards']['K/21780001']['52003'], pool=pool, paths=ps,
               monsters={k_: dict(hp=m['Health'], lv=m['Level']) for k_, m in d['Config']['Monsters'].items()},
               base_monsters=P1['monsters'], curve_per_ext=dict(kills=k1, dmg=d1, base_kills=k0, base_dmg=d0))
    json.dump(out, open('nobounce_p1.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('done g', g, 'kill_p', out['kill_p'])
