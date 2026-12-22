# 第 2 个猎手（霍普金斯，至尊通行证解锁）攻击加成，与特权骰加伤相加（12-10 定 +10%，12-11 改 +20%）。
# 不买特权：路径原骰数、无血加成、无自动复活；买 3 档：+102/+8 骰、血+6、自动复活、击杀×150%。
# 用法：python -X utf8 priv_hunter.py
import json, copy, sys
sys.stdout.reconfigure(encoding='utf-8')
exec(open('nobounce_priv.py', encoding='utf-8').read().split('\nres = {}')[0])
import os
ALL = json.load(open('priv_hunter.json', encoding='utf-8')) if os.path.exists('priv_hunter.json') else {}
for priv, D, K in [(False, 0, 1.0), (False, 0.1, 1.0), (False, 0.2, 1.0), (True, 0.2, 1.5), (True, 0.3, 1.5), (True, 0.4, 1.5), (True, 0.5, 1.5), (True, 0.7, 1.5)]:
    if all(f"{'P' if priv else 'N'}_D{D}_{k}" in ALL for k in ('midgen', 'big', 'whale')): continue
    d = copy.deepcopy(BASE); c = d['Config']
    if priv:
        for k in ('InitialPieceHP', 'InitialPieceMaxHP', 'PieceMaxHPLimit'): c[k] += 6
    for k in d['Rewards']:
        if k.startswith('K/'): d['Rewards'][k] = {i: q * K for i, q in d['Rewards'][k].items()}
    for sq in c['Squares'].values():
        for e in sq['Effects']:
            if e['Type'] == 'Attack': e['Values'] = [int((v * round(100 * (1 + D)) + 50) // 100) for v in e['Values']]
    tag = f"{'P' if priv else 'N'}_D{D}"; fx = W + f'x3_hunter_{tag}.json'; json.dump(d, open(fx, 'w', encoding='utf-8'), ensure_ascii=False)
    for p in PATHS:
        if p['key'] not in ('midgen', 'big', 'whale'): continue
        dice, spec = (p['dice'] + 102, p['spec'] + 8) if priv else (p['dice'], p['spec']); pol = p['policy'] if p['policy'] != 'none' else 'random'
        sp = W + f"runs/hunter_{tag}_{p['key']}.spec.json"; out = W + f"runs/hunter_{tag}_{p['key']}.json"
        json.dump(dict(Fixture=fx, Runs=1000, MaxExternal=dice, Checkpoints=[dice], Tolerance=0.01, SpecInitial=spec, SpecPolicy=pol,
                       GreedyMinDamage=14, Seed=20261201, AutoRevive=priv), open(sp, 'w'))
        r = subprocess.run(['dotnet', RUN, sp, out], capture_output=True, text=True)
        if r.returncode: raise SystemExit(r.stderr[-500:])
        R = json.load(open(out, encoding='utf-8')); F = R['Final']['Runs']; it = dict(R['Final']['ItemsMean'])
        dr = [dmg_rewards(x['Damage'], V) for x in F]; it['52003'] = it.get('52003', 0) + st.mean(x[0] for x in dr)
        v = value(it) / 500; usd = p['usd'] + (59.99 if priv else 0)
        ALL[f"{tag}_{p['key']}"] = dict(value=v, roi=v / usd)
        print(tag, p['name'], f"{v / usd:.2f}×", flush=True)
json.dump(ALL, open('priv_hunter.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
