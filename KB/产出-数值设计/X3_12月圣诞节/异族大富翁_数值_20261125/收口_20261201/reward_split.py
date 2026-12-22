# 异族大富翁一期（无返骰重构定稿夹具）· 奖励 ROI 按来源拆分（12-10）
# 做法：给各来源的道具打临时 ID（阶段代币 9001202、复活代币 8001202、击杀信物 7052003），真引擎跑六条路径（+ 可选一键特权），
#   代币按「总代币兑集市的平均单价」分摊到各来源；伤害档信物 / 纪念卡按 dmg_rewards 计；纪念卡不估值（同 12-01 口径）。
# 用法：python -X utf8 reward_split.py [base|priv3] > 奖励ROI分配_20261210.md
import json, copy, subprocess, statistics as st, sys
sys.stdout.reconfigure(encoding='utf-8')
exec(open('finalize.py', encoding='utf-8').read().split('\nout = dict(')[0])   # P, coin_value, PATHS, dmg_rewards
W = 'E:/X3Worktrees/mm-sim-20261201/'; RUN = W + 'build/binsim_priv/MonsterMonopoly.Sim.dll'
O = json.load(open('nobounce_p1.json', encoding='utf-8')); V = dict(T=O['T'], sig=[3, 5, 3, 8, 5, 0, 8], card=[0, 0, 2, 2, 2, 2, 0])
MODE = sys.argv[1] if len(sys.argv) > 1 else 'base'
TAG = {'S': {1202: 9001202}, 'D': {1202: 8001202}, 'K': {52003: 7052003}}
d = json.load(open(W + 'x3_nbv_final.json', encoding='utf-8'))
for k in list(d['Rewards']):
    h = k.split('/')[0]
    if h in TAG: d['Rewards'][k] = {str(TAG[h].get(int(i), int(i))): q * (2.0 if MODE == 'priv3' and h == 'K' else 1.0) for i, q in d['Rewards'][k].items()}
if MODE == 'priv3':
    for k in ('InitialPieceHP', 'InitialPieceMaxHP', 'PieceMaxHPLimit'): d['Config'][k] += 6
fx = W + f'x3_split_{MODE}.json'; json.dump(d, open(fx, 'w', encoding='utf-8'), ensure_ascii=False)
EXTRA = dict(usd=59.99, dice=102, spec=8) if MODE == 'priv3' else dict(usd=0, dice=0, spec=0)
SRC = ['投骰奖励（落格）', '阶段奖励', '击杀奖励', '伤害档奖励', '复活奖励']
rows = []
for p in PATHS:
    dice, spec = p['dice'] + EXTRA['dice'], p['spec'] + EXTRA['spec']
    pol = p['policy'] if p['policy'] != 'none' or spec == 0 else 'random'
    sp = W + f"runs/split_{MODE}_{p['key']}.spec.json"; out = W + f"runs/split_{MODE}_{p['key']}.json"
    json.dump(dict(Fixture=fx, Runs=1000, MaxExternal=dice, Checkpoints=[dice], Tolerance=0.01, SpecInitial=spec, SpecPolicy=pol, GreedyMinDamage=14,
                   Seed=20261201, AutoRevive=MODE == 'priv3'), open(sp, 'w'))
    r = subprocess.run(['dotnet', RUN, sp, out], capture_output=True, text=True)
    if r.returncode: raise SystemExit(r.stderr[-800:])
    R = json.load(open(out, encoding='utf-8')); F = R['Final']['Runs']; it = {k: v for k, v in R['Final']['ItemsMean'].items()}
    dr = [dmg_rewards(x['Damage'], V) for x in F]; tier_sig = st.mean(x[0] for x in dr); cards = st.mean(x[1] for x in dr)
    coins = {'R': it.get('1202', 0), 'S': it.get('9001202', 0), 'D': it.get('8001202', 0)}; tc = sum(coins.values())
    cpx = coin_value(tc) / tc if tc else 0   # 每代币平均价值（钻）
    pool = sum(q * P[i] for i, q in it.items() if i in P and i not in ('1202', '52003')) + coins['R'] * cpx
    v = {'投骰奖励（落格）': pool, '阶段奖励': coins['S'] * cpx, '击杀奖励': it.get('7052003', 0) * P['52003'],
         '伤害档奖励': tier_sig * P['52003'], '复活奖励': coins['D'] * cpx}
    v = {k: x / 500 for k, x in v.items()}; tot = sum(v.values()); usd = p['usd'] + EXTRA['usd']
    rows.append(dict(p=p, v=v, tot=tot, usd=usd, dice=dice, cards=cards, cpx=cpx, kills=st.mean(x['Kills'] for x in F), recov=st.mean(x['Recov'] for x in F),
                     tc=tc, rolls=st.mean(x['Attacks'] for x in F) if 'Attacks' in F[0] else None))

title = '一键买齐特权（$59.99）' if MODE == 'priv3' else '不买特权'
print(f'## 奖励 ROI 分配 · {title}\n')
print('|路径|投入|外部骰|' + '|'.join(SRC) + '|合计|ROI|')
print('|---|---|---|' + '---|' * len(SRC) + '---|---|')
for x in rows:
    cells = '|'.join(f"${x['v'][s]:,.0f}（{x['v'][s] / x['tot']:.0%}）" for s in SRC)
    roi = f"{x['tot'] / x['usd']:.2f}×" if x['usd'] else '—'
    print(f"|{x['p']['name']}|${x['usd']:,.2f}|{x['dice']:,}|{cells}|${x['tot']:,.0f}|{roi}|")
print('\n按 ROI 贡献（各来源价值 ÷ 投入）：\n')
print('|路径|' + '|'.join(SRC) + '|合计|')
print('|---|' + '---|' * len(SRC) + '---|')
for x in rows:
    if not x['usd']: continue
    print(f"|{x['p']['name']}|" + '|'.join(f"{x['v'][s] / x['usd']:.2f}×" for s in SRC) + f"|{x['tot'] / x['usd']:.2f}×|")
print('\n每外部骰价值（$ / 骰）：\n')
print('|路径|' + '|'.join(SRC) + '|合计|击杀|复活|代币均价（钻 / 个）|')
print('|---|' + '---|' * len(SRC) + '---|---|---|---|')
for x in rows:
    print(f"|{x['p']['name']}|" + '|'.join(f"{x['v'][s] / x['dice']:.3f}" for s in SRC) + f"|{x['tot'] / x['dice']:.3f}|{x['kills']:.0f}|{x['recov']:.0f}|{x['cpx']:.2f}|")
print(f"\n纪念卡（伤害档，不估值）：" + '，'.join(f"{x['p']['name']} {x['cards']:.1f}" for x in rows) + '\n')
