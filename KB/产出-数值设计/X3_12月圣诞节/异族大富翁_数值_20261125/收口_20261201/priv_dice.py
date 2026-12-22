# 3 档特权「不升格子，靠角色 + 骰子拉强度」（12-10）：格子全 Lv1；角色 = 血 +6 + 自动复活；
# 骰子 = 特权骰伤害 +D%（只放大攻击格，回血不变）；击杀奖励倍率 K。买一键 $59.99（+102 骰 +8 指定骰）。看哪组守住 ≤8×。
# 用法：python -X utf8 priv_dice.py
import json, copy, sys
sys.stdout.reconfigure(encoding='utf-8')
exec(open('nobounce_priv.py', encoding='utf-8').read().split('\nres = {}')[0])
ALL = {}
for D, K in [(0, 2.0), (0, 1.0), (0.2, 1.0), (0.3, 1.0), (0.5, 1.0), (0.2, 1.5)]:
    d = copy.deepcopy(BASE); c = d['Config']
    for k in ('InitialPieceHP', 'InitialPieceMaxHP', 'PieceMaxHPLimit'): c[k] += 6
    for k in d['Rewards']:
        if k.startswith('K/'): d['Rewards'][k] = {i: q * K for i, q in d['Rewards'][k].items()}
    for sq in c['Squares'].values():
        for e in sq['Effects']:
            if e['Type'] == 'Attack': e['Values'] = [int(round(v * (1 + D))) for v in e['Values']]
    tag = f'D{D}_K{K}'; fx = W + f'x3_dice_{tag}.json'; json.dump(d, open(fx, 'w', encoding='utf-8'), ensure_ascii=False)
    for p in PATHS:
        if p['key'] not in ('free', 'small', 'midgen', 'big', 'whale'): continue
        dice, spec = p['dice'] + 102, p['spec'] + 8; pol = p['policy'] if p['policy'] != 'none' else 'random'
        sp = W + f"runs/dice_{tag}_{p['key']}.spec.json"; out = W + f"runs/dice_{tag}_{p['key']}.json"
        json.dump(dict(Fixture=fx, Runs=1000, MaxExternal=dice, Checkpoints=[dice], Tolerance=0.01, SpecInitial=spec, SpecPolicy=pol,
                       GreedyMinDamage=14, Seed=20261201, AutoRevive=True), open(sp, 'w'))
        r = subprocess.run(['dotnet', RUN, sp, out], capture_output=True, text=True)
        if r.returncode: raise SystemExit(r.stderr[-500:])
        R = json.load(open(out, encoding='utf-8')); F = R['Final']['Runs']; it = dict(R['Final']['ItemsMean'])
        dr = [dmg_rewards(x['Damage'], V) for x in F]; it['52003'] = it.get('52003', 0) + st.mean(x[0] for x in dr)
        v = value(it) / 500; usd = p['usd'] + 59.99
        ALL[f"{tag}_{p['key']}"] = dict(value=v, roi=v / usd, kills=st.mean(x['Kills'] for x in F), tiers=st.mean(x[2] for x in dr))
        print(tag, p['name'], f"{v / usd:.2f}×", f"击杀 {ALL[f'{tag}_' + p['key']]['kills']:.0f}", f"伤害档 {ALL[f'{tag}_' + p['key']]['tiers']:.1f}", flush=True)
json.dump(ALL, open('priv_dice.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
