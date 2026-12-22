# 3 档特权「格子满级」实测（12-10）：一期格子 Lv1 = 普通 8 / 高级 24 / 回血 7（定稿）。若配成 MaxLevel=3，普通玩家永远 Lv1，
# 只有 3 档特权被拉到 Lv3。这里按 Lv3 = Lv1 × L 四种取值，叠 3 档其余效果（血+6、击杀×200%、自动复活、一键礼包骰），看 ROI。
# 用法：python -X utf8 priv_grid.py
import json, copy, sys
sys.stdout.reconfigure(encoding='utf-8')
src = open('nobounce_priv.py', encoding='utf-8').read().split('\nres = {}')[0]
exec(src)
ALL = {}
for L in (1.0, 1.5, 2.0, 3.0):
    d = copy.deepcopy(BASE); c = d['Config']
    for k in ('InitialPieceHP', 'InitialPieceMaxHP', 'PieceMaxHPLimit'): c[k] += 6
    for k in d['Rewards']:
        if k.startswith('K/'): d['Rewards'][k] = {i: q * 2.0 for i, q in d['Rewards'][k].items()}
    for sq in c['Squares'].values():
        for e in sq['Effects']:
            if e['Type'] in ('Attack', 'Recover'): e['Values'] = [int(round(v * L)) for v in e['Values']]
    fx = W + f'x3_grid_L{L}.json'; json.dump(d, open(fx, 'w', encoding='utf-8'), ensure_ascii=False)
    for p in PATHS:
        if p['key'] not in ('free', 'midgen', 'big', 'whale'): continue
        dice, spec = p['dice'] + 102, p['spec'] + 8; pol = p['policy'] if p['policy'] != 'none' else 'random'
        sp = W + f"runs/grid_L{L}_{p['key']}.spec.json"; out = W + f"runs/grid_L{L}_{p['key']}.json"
        json.dump(dict(Fixture=fx, Runs=1000, MaxExternal=dice, Checkpoints=[dice], Tolerance=0.01, SpecInitial=spec, SpecPolicy=pol,
                       GreedyMinDamage=14, Seed=20261201, AutoRevive=True), open(sp, 'w'))
        r = subprocess.run(['dotnet', RUN, sp, out], capture_output=True, text=True)
        if r.returncode: raise SystemExit(r.stderr[-500:])
        R = json.load(open(out, encoding='utf-8')); F = R['Final']['Runs']; it = dict(R['Final']['ItemsMean'])
        dr = [dmg_rewards(x['Damage'], V) for x in F]; it['52003'] = it.get('52003', 0) + st.mean(x[0] for x in dr)
        v = value(it) / 500; usd = p['usd'] + 59.99
        ALL[f"{L}_{p['key']}"] = dict(value=v, roi=v / usd, kills=st.mean(x['Kills'] for x in F))
        print(L, p['name'], f"${v:,.0f}", f"{v / usd:.2f}×", f"击杀 {ALL[f'{L}_{p[chr(107)+chr(101)+chr(121)]}']['kills']:.0f}", flush=True)
json.dump(ALL, open('priv_grid.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
