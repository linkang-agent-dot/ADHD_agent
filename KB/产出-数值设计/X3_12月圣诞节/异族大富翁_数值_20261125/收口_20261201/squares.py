# 表 0 格子明细：真引擎格子 runner（E:\X3Worktrees\mm-sim-20261201\sim_sq\SquareRunner.cs）结果 → squares.json
# 估值同 finalize.py 价本；代币按「该玩家 0~1500 骰攒下的总代币」的集市均价线性折算，保证各行加总 = 表 1 的 0~1500 平均每骰返还
import json, statistics as st, sys
sys.stdout.reconfigure(encoding='utf-8')
src = open('finalize.py', encoding='utf-8').read().split('\nout = dict(')[0]
exec(src)   # → P, coin_value, value, dmg_rewards ...
RUNS = 'E:/X3Worktrees/mm-sim-20261201/runs/'
FX = json.load(open('E:/X3Worktrees/mm-sim-20261201/x3_B.json', encoding='utf-8'))['Config']['Squares']
SIG = dict(B=[4, 6, 4, 10, 6, 0, 10], x08=[3, 5, 3, 8, 5, 0, 8])
CN = dict(Start='起点', MagicDice='魔法骰', IceAttack='冰攻击', FireAttack='火攻击', WeaponAttack='武器攻击', Recover='回血',
          RecoverSpecial='特殊回血', Upgrade='升级')
TGT = dict(IceAttack='冰', FireAttack='火', WeaponAttack='武器', Recover='回血')


def desc(sid):
    c = FX[str(sid)]; t = c['Type']; ef = c['Effects']
    if t == 'Start': return '起点：攻击 6（经过也触发）'
    if t == 'MagicDice': return '魔法骰：随机回满血 / 升级格子 / 免伤 / 怪技能失效'
    if t in ('IceAttack', 'FireAttack'): return f"{CN[t]}：伤害 {'/'.join(map(str, ef[0]['Values']))}（1/2/3 级）"
    if t == 'WeaponAttack':
        return f"{CN[t]}：伤害 {'/'.join(map(str, ef[0]['Values']))}" + ('（无视抗性）' if ef[0]['IgnoreResistance'] else '')
    if t == 'Recover': return f"回血 {'/'.join(map(str, ef[0]['Values']))}"
    if t == 'RecoverSpecial': return f"血上限 +6，回血 {'/'.join(map(str, ef[1]['Values']))}"
    if t == 'Upgrade': return '升级一格' + '+'.join(TGT[e['TargetType']] for e in ef) + '格'
    return t


def analyse(tag):
    R = json.load(open(RUNS + f'squares_{tag}.json', encoding='utf-8'))
    E = R['Externals']; n = R['Runs']
    # 伤害档信物：取同一 fixture 的 1500 骰曲线（同种子同规则 → 同一批玩家）
    cv = json.load(open(RUNS + f"final_{'B' if tag == 'B' else tag}_curve.json", encoding='utf-8'))
    c1500 = next(c for c in cv['Checkpoints'] if c['External'] == 1500)
    V = dict(T=[300, 1000, 2200, 4400, 6300, 9500, 11100], sig=SIG[tag], card=[0, 0, 2, 2, 2, 2, 0])
    tier_sig = st.mean(dmg_rewards(d, V)[0] for d in c1500['Damage'])      # 每人
    # 全部道具（每人）→ 代币均价
    allc = sum(d.get('item:1202', 0) for d in R['Sources'].values()) + R['Pool'].get('1202', 0) + R['Revive'].get('1202', 0)
    coin_px = coin_value(allc / n) / (allc / n)       # 钻/币
    def val(items):   # items: 总量（全部玩家）→ 每外部骰 $
        v = sum(q * P[i] for i, q in items.items() if i in P and i != '1202') + items.get('1202', 0) * coin_px
        return v / E / 500
    tot_dmg = R['Damage']
    rows = []
    for k, d in R['Sources'].items():
        it = {kk[5:]: vv for kk, vv in d.items() if kk.startswith('item:')}
        share = d.get('dmg', 0) / tot_dmg
        v_items = val(it); v_tier = tier_sig * n * share * P['52003'] / E / 500
        rows.append(dict(key=k, land=d.get('land', 0) / E, dmg_per_land=(d.get('dmg', 0) / d['land']) if d.get('land') else None,
                         dmg_share=share, per_dice=v_items + v_tier, per_dice_stage_kill=v_items, per_dice_tier=v_tier,
                         lvl=(R['LevelSum'][k] / d['land']) if d.get('land') else None))
    for r in rows: r['per_land'] = r['per_dice'] / r['land'] if r['land'] else None
    pool = val(R['Pool']); revive = val(R['Revive'])
    total = sum(r['per_dice'] for r in rows) + pool + revive
    # 对账：表 1 口径 = value(1500 骰累计) / 1500
    items1500 = dict(c1500['ItemsMean']); items1500['52003'] = items1500.get('52003', 0) + tier_sig
    t1 = value(items1500) / 1500 / 500
    return dict(rows=rows, pool=pool, revive=revive, total=total, table1=t1, coin_px=coin_px, rolls_per_ext=R['Rolls'] / E,
                tier_sig=tier_sig, kills_per_ext=R['Kills'] / E, recov_per_ext=R['Recovs'] / E, dmg_per_ext=tot_dmg / E,
                order=[s['ID'] for s in R['Squares']], types={str(s['ID']): s['Type'] for s in R['Squares']},
                pool_items={k: v / E for k, v in R['Pool'].items()}, revive_items={k: v / E for k, v in R['Revive'].items()})


out = {t: analyse(t) for t in ['B', 'x08']}
out['desc'] = {sid: desc(sid) for sid in FX}
json.dump(out, open('squares.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for t in ['B', 'x08']:
    o = out[t]; print('==', t, 'total', round(o['total'], 4), 'table1', round(o['table1'], 4), 'diff', f"{(o['total'] / o['table1'] - 1) * 100:+.2f}%",
                      'pool', round(o['pool'], 3), 'revive', round(o['revive'], 3), 'coinpx', round(o['coin_px'], 2), 'rolls/ext', round(o['rolls_per_ext'], 3))
    for r in sorted(o['rows'], key=lambda r: -r['per_dice']):
        print(f"{r['key']:>9} {out['desc'].get(r['key'], r['key'])[:22]:<24} land {r['land']:.4f} dmg/land {r['dmg_per_land'] and round(r['dmg_per_land'], 2)} lvl {r['lvl'] and round(r['lvl'], 2)} "
              f"perdice ${r['per_dice']:.3f} perland {r['per_land'] and round(r['per_land'], 3)} share {r['dmg_share'] * 100:.1f}%")
