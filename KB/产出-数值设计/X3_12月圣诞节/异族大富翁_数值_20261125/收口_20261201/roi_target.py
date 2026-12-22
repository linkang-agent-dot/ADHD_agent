# 异族大富翁一期（无返骰）· 按 ROI 目标定档（12-10 用户：「买了特权最大 ROI 应该是 8×，不买就是 4×」）
# 第 1 步：核心产出整体 ×s（投骰池各道具期望、阶段代币、击杀信物、复活代币、伤害档信物；纪念卡 / 集市价格不动），
#         二分 s 让「中大额·一般·不买」= 4.0×（付费路径里 ROI 最高的一条，小额靠免费骰不算）。
# 第 2 步：在 ×s 夹具上叠特权（效果同 nobounce_priv.py），六条路径 × 0~3 档真引擎重跑，看买了以后的 ROI。
# 用法：python -X utf8 roi_target.py [目标ROI=4.0]  → roi_target.json + 打印表
import json, copy, subprocess, statistics as st, sys
sys.stdout.reconfigure(encoding='utf-8')
exec(open('finalize.py', encoding='utf-8').read().split('\nout = dict(')[0])   # P, value, PATHS, dmg_rewards
W = 'E:/X3Worktrees/mm-sim-20261201/'; RUN = W + 'build/binsim_priv/MonsterMonopoly.Sim.dll'
O = json.load(open('nobounce_p1.json', encoding='utf-8')); SIG = [3, 5, 3, 8, 5, 0, 8]; CARD = [0, 0, 2, 2, 2, 2, 0]
BASE = json.load(open(W + 'x3_nbv_final.json', encoding='utf-8'))
TIER = {0: dict(name='不买', usd=0, dice=0, spec=0, m=1.0), 1: dict(name='1 档', usd=9.99, dice=12, spec=1, m=1.25),
        2: dict(name='1+2 档', usd=29.98, dice=37, spec=3, m=1.5), 3: dict(name='一键买齐', usd=59.99, dice=102, spec=8, m=2.0)}
TARGET = float(sys.argv[1]) if len(sys.argv) > 1 else 4.0


def fixture(s, t, tag):
    d = copy.deepcopy(BASE); c = d['Config']
    for k in d['Rewards']:
        mult = s * (TIER[t]['m'] if k.startswith('K/') else 1.0)
        d['Rewards'][k] = {i: q * mult for i, q in d['Rewards'][k].items()}
    if t >= 1:
        for k in ('InitialPieceHP', 'InitialPieceMaxHP', 'PieceMaxHPLimit'): c[k] += 6
    fx = W + f'x3_roi_{tag}.json'; json.dump(d, open(fx, 'w', encoding='utf-8'), ensure_ascii=False); return fx


def path(fx, p, t, s, tag):
    dice, spec = p['dice'] + TIER[t]['dice'], p['spec'] + TIER[t]['spec']
    pol = p['policy'] if p['policy'] != 'none' or spec == 0 else 'random'
    sp = W + f"runs/roi_{tag}_{p['key']}.spec.json"; out = W + f"runs/roi_{tag}_{p['key']}.json"
    json.dump(dict(Fixture=fx, Runs=1000, MaxExternal=dice, Checkpoints=[dice], Tolerance=0.01, SpecInitial=spec, SpecPolicy=pol,
                   GreedyMinDamage=14, Seed=20261201, AutoRevive=(t == 3)), open(sp, 'w'))
    r = subprocess.run(['dotnet', RUN, sp, out], capture_output=True, text=True)
    if r.returncode: raise SystemExit(r.stderr[-800:])
    R = json.load(open(out, encoding='utf-8')); F = R['Final']['Runs']; it = dict(R['Final']['ItemsMean'])
    V = dict(T=O['T'], sig=[x * s for x in SIG], card=CARD)
    dr = [dmg_rewards(x['Damage'], V) for x in F]; it['52003'] = it.get('52003', 0) + st.mean(x[0] for x in dr)
    usd = p['usd'] + TIER[t]['usd']; v = value(it) / 500
    return dict(usd=usd, value=v, roi=v / usd if usd else None, signets=it['52003'], coins=it.get('1202', 0),
                kills=st.mean(x['Kills'] for x in F), recov=st.mean(x['Recov'] for x in F))


mid = next(p for p in PATHS if p['key'] == 'midgen')
lo, hi = 0.2, 1.0
for _ in range(10):
    s = (lo + hi) / 2; r = path(fixture(s, 0, 'probe'), mid, 0, s, 'probe')
    if r['roi'] > TARGET: hi = s
    else: lo = s
s = round((lo + hi) / 2, 4); print('s', s, flush=True)
res = {}
for t in TIER:
    fx = fixture(s, t, f't{t}')
    for p in PATHS: res[f"{t}_{p['key']}"] = path(fx, p, t, s, f't{t}')
json.dump(dict(target=TARGET, s=s, res=res), open('roi_target.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('|路径|' + '|'.join(f"{TIER[t]['name']}" for t in TIER) + '|')
for p in PATHS:
    print(f"|{p['name']}|" + '|'.join(f"${res[f'{t}_{p['key']}']['value']:,.0f} / " + (f"{res[f'{t}_{p['key']}']['roi']:.2f}×" if res[f'{t}_{p['key']}']['roi'] else '—') for t in TIER) + '|')
