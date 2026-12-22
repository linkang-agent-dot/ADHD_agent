# 异族大富翁一期（无返骰重构）· 买特权的投入 / 养成产出（12-10）
# 在 nobounce_p1.py 的定稿夹具 x3_nbv_final.json 上叠加特权效果，真引擎重跑六条路径 × 0~3 档：
#   血上限 +6（Initial HP / MaxHP / MaxHPLimit 各 +6，等价服务端 ApplyPrivilege + 换盘保留加成）
#   击杀奖励 ×125% / 150% / 200%（无返骰后击杀奖励只有信物；服务端四桶取整的期望 = 倍率）
#   2 档复活耗 1 骰：配置 RecoverDiceCount 本来就是 1，无变化
#   3 档自动复活：每投结束血量 <0 立即回 RecoverHP，不耗骰、不发复活奖励（运行器 binsim_priv 的 AutoRevive）
#   格子满级：一期全 1 级（复查报告 D2-A），不生效
# 特权礼包（夹具 R9 值，ChainPack 顺序买）：1 档 $9.99 = 12 普通骰 + 1 指定骰；2 档 $19.99 = 25 + 2；3 档 $49.99 = 65 + 5；
#   一键买齐 $59.99 = 三档全部。3 档按一键 $59.99 算（比逐档 $79.97 便宜）。礼包直给的钻石 / VIP / 暗夜教母皮肤不计（同 12-01 口径）。
# 用法：python -X utf8 nobounce_priv.py > 无返骰重构_特权投入与养成产出_20261210.md
import json, copy, subprocess, statistics as st, sys
sys.stdout.reconfigure(encoding='utf-8')
exec(open('finalize.py', encoding='utf-8').read().split('\nout = dict(')[0])   # P, SHELF_VALUE, value, PATHS, dmg_rewards
W = 'E:/X3Worktrees/mm-sim-20261201/'; RUN = W + 'build/binsim_priv/MonsterMonopoly.Sim.dll'
O = json.load(open('nobounce_p1.json', encoding='utf-8')); V = dict(T=O['T'], sig=[3, 5, 3, 8, 5, 0, 8], card=[0, 0, 2, 2, 2, 2, 0])
BASE = json.load(open(W + 'x3_nbv_final.json', encoding='utf-8'))
TIER = {0: dict(name='不买', usd=0, dice=0, spec=0, m=1.0),
        1: dict(name='特权 1 档', usd=9.99, dice=12, spec=1, m=1.25),
        2: dict(name='特权 1+2 档', usd=29.98, dice=37, spec=3, m=1.5),
        3: dict(name='一键买齐（3 档）', usd=59.99, dice=102, spec=8, m=2.0)}
ORDER = ['52003', '19003', '55101', '55100', '165905']
NAME = {'52003': '信物', '19003': '技能书', '55101': '金属', '55100': '木板', '165905': '材料袋'}


def fixture(t):
    d = copy.deepcopy(BASE); c = d['Config']
    if t >= 1:
        for k in ('InitialPieceHP', 'InitialPieceMaxHP', 'PieceMaxHPLimit'): c[k] += 6
    for k in d['Rewards']:
        if k.startswith('K/'): d['Rewards'][k] = {i: q * TIER[t]['m'] for i, q in d['Rewards'][k].items()}
    fx = W + f'x3_nbv_priv{t}.json'; json.dump(d, open(fx, 'w', encoding='utf-8'), ensure_ascii=False); return fx


def exchange(coins):
    got, left = {}, coins
    for i, c, lim, _ in sorted(SHELF_VALUE, key=lambda s: -P[s[0]] / s[1]):
        n = min(lim, int(left // c)); left -= n * c
        if n: got[i] = got.get(i, 0) + n
    return got


res = {}
for t in TIER:
    fx = fixture(t)
    for p in PATHS:
        dice, spec = p['dice'] + TIER[t]['dice'], p['spec'] + TIER[t]['spec']
        pol = p['policy'] if p['policy'] != 'none' or spec == 0 else 'random'
        s = dict(Fixture=fx, Runs=1000, MaxExternal=dice, Checkpoints=[dice], Tolerance=0.01, SpecInitial=spec, SpecPolicy=pol,
                 GreedyMinDamage=14, Seed=20261201, AutoRevive=(t == 3))
        sp = W + f"runs/nbv_priv{t}_{p['key']}.spec.json"; out = W + f"runs/nbv_priv{t}_{p['key']}.json"
        json.dump(s, open(sp, 'w')); r = subprocess.run(['dotnet', RUN, sp, out], capture_output=True, text=True)
        if r.returncode: raise SystemExit(r.stderr[-800:])
        R = json.load(open(out, encoding='utf-8')); F = R['Final']['Runs']; it = dict(R['Final']['ItemsMean'])
        dr = [dmg_rewards(x['Damage'], V) for x in F]; it['52003'] = it.get('52003', 0) + st.mean(x[0] for x in dr)
        v = value(it) / 500; mk = exchange(it.get('1202', 0)); tot = {i: it.get(i, 0) + mk.get(i, 0) for i in P if i != '1202'}
        hours = (tot['11002'] * 5 + tot['11003'] * 30 + tot['11004'] * 60) / 60
        res[(t, p['key'])] = dict(usd=p['usd'] + TIER[t]['usd'], dice=dice, spec=spec, value=v, tot=tot, hours=hours,
                                  kills=st.mean(x['Kills'] for x in F), recov=st.mean(x['Recov'] for x in F), cards=st.mean(x[1] for x in dr))

print('# 异族大富翁 · 一期无返骰重构：买特权的投入与养成产出（2026-12-10）\n')
print('> 真引擎（规则 cb1b8d19b8f + 定稿夹具 x3_nbv_final.json），每格 1,000 人均值；生成脚本 `nobounce_priv.py`，效果口径见脚本头注释。')
print('> 特权礼包：1 档 $9.99（12 骰 + 1 指定骰）、2 档 $19.99（25 + 2）、3 档 $49.99（65 + 5），一键买齐 $59.99。礼包直给的钻石 / VIP / 皮肤不计价值。\n')
for p in PATHS:
    k = p['key']; b = res[(0, k)]
    print(f"## {p['name']}（基础：{p['buy']}）\n")
    print('|买法|总投入|外部骰 / 指定骰|' + '|'.join(NAME[i] for i in ORDER) + '|加速（小时）|纪念卡|击杀|复活|总价值|ROI|比不买多|多花的钱换来|')
    print('|---|---|---|' + '---|' * len(ORDER) + '---|---|---|---|---|---|---|---|')
    for t in TIER:
        x = res[(t, k)]; roi = f"{x['value'] / x['usd']:.2f}×" if x['usd'] else '—'
        extra = '' if t == 0 else f"+{x['value'] / b['value'] - 1:.0%}"
        per = '' if t == 0 else f"{(x['value'] - b['value']) / TIER[t]['usd']:.1f}×"
        cells = '|'.join(f"{x['tot'][i]:,.0f}" if x['tot'][i] >= 10 else f"{x['tot'][i]:.1f}" for i in ORDER)
        print(f"|{TIER[t]['name']}|${x['usd']:,.2f}|{x['dice']:,} / {x['spec']}|{cells}|{x['hours']:,.0f}|{x['cards']:.1f}|{x['kills']:.0f}|{x['recov']:.0f}|${x['value']:,.0f}|{roi}|{extra}|{per}|")
    print()
print('「多花的钱换来」= (买特权后总价值 − 不买的总价值) ÷ 特权花费，即特权这笔钱自身的 ROI（含礼包骰子和特权效果）。')
json.dump({f'{t}_{k}': v for (t, k), v in res.items()}, open('nobounce_priv.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
