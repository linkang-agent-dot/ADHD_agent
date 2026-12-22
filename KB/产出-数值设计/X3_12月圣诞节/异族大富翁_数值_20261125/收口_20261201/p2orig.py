# 表 0b：P2 原版异族大富翁（活动 21127704 → 地图 21510014，28 格）逐格价值 → p2orig.json
# 引擎：同一份开发分支规则（cb1b8d19b8f 冻结副本），只把 BoardSize 常量改成 28（E:/X3Worktrees/mm-sim-20261201/sim_sq28），
#       夹具 = 开发目录 16格对照_冻结证据/fixture28.json（P2 2026-07-09 归档配置：28 格、20 只原版 BOSS、原版奖励）。
# 估值：P2 自己的道具价值表 item.tsv 的 A_FLT_value（P2 钻石），归档 E:/P2/_bak_Config_submodule_20260709/fo/config/item.tsv。
#       P2 与 X3 道具大多对不上（资源、训练/治疗加速、抽奖券、机甲经验…），不折美元；跨游戏只比「价值比例」和「每骰价值 ÷ 骰子自身价值」。
import json, sys
sys.stdout.reconfigure(encoding='utf-8')
R = json.load(open('E:/X3Worktrees/mm-sim-20261201/runs/squares_p2orig28.json', encoding='utf-8'))
FX = json.load(open('E:/X3Worktrees/mm-sim-20261201/fixture28_copy.json', encoding='utf-8'))['Config']['Squares']
# item.tsv 行号: 值（P2 钻石）
PV = {'11111001': (3, '1万粮食', 25), '11111005': (7, '1万钢铁', 25), '11111019': (21, '10 CDs', 10), '11111020': (22, '50 CDs', 50),
      '11111027': (29, '5 电池', 5), '11111141': (78, '1 分钟治疗加速', 3), '11111144': (81, '15 分钟治疗加速', 35),
      '11111151': (88, '1 分钟训练加速', 3), '11111154': (91, '15 分钟训练加速', 35), '11112769': (966, '异族兑换道具', 100),
      '11114330': (1212, '高级资源自选宝箱 10 万', 200), '11116005': (1310, '英雄经验 1 万', 80), '11116110': (1322, '橙色升星经验 100', 750),
      '11116401': (1408, '普通奖池抽奖券', 150), '11116402': (1409, '高级奖池抽奖券', 600), '11117024': (1448, '高级探测抽奖券', 600),
      '11117032': (1456, '普通探测抽奖券', 200), '11117068': (1489, '军备零件箱', 16), '11118002': (2003, '机甲经验 1 万', 80),
      '11119797': (2914, '成长线自选宝箱 2', 4000)}
DICE = 700   # 11112765 普通骰 A_FLT_value（item.tsv 第 962 行）
E = R['Externals']; n = R['Runs']


def v(items):
    miss = [i for i in items if i not in PV]
    assert not miss, miss
    return sum(q * PV[i][2] for i, q in items.items()) / E


rows = {}
for k, d in R['Sources'].items():
    it = {kk[5:]: vv for kk, vv in d.items() if kk.startswith('item:')}
    rows[k] = dict(land=d.get('land', 0) / E, per_dice=v(it), dmg_share=d.get('dmg', 0) / R['Damage'],
                   per_land=(v(it) / (d['land'] / E)) if d.get('land') else None, dmg_per_land=(d.get('dmg', 0) / d['land']) if d.get('land') else None)
pool, revive = v(R['Pool']), v(R['Revive'])
total = sum(r['per_dice'] for r in rows.values()) + pool + revive
types = {str(i): FX[str(i)]['Type'] for i in json.load(open('E:/X3Worktrees/mm-sim-20261201/fixture28_copy.json', encoding='utf-8'))['Config']['BoardSquareIDs']}
bytype = {}
for sid, t in types.items():
    r = rows.get(sid, dict(land=0, per_dice=0))
    b = bytype.setdefault(t, dict(n=0, land=0, per_dice=0)); b['n'] += 1; b['land'] += r['land']; b['per_dice'] += r['per_dice']
for b in bytype.values(): b['per_land'] = b['per_dice'] / b['land'] if b['land'] else 0
# 道具构成（全来源）
allit = {}
for d in R['Sources'].values():
    for kk, vv in d.items():
        if kk.startswith('item:'): allit[kk[5:]] = allit.get(kk[5:], 0) + vv
for src in (R['Pool'], R['Revive']):
    for kk, vv in src.items(): allit[kk] = allit.get(kk, 0) + vv
mix = sorted(((PV[i][1], q / E, q * PV[i][2] / E / total) for i, q in allit.items()), key=lambda x: -x[2])
out = dict(total=total, per_dice_ratio=total / DICE, pool=pool, revive=revive, rows=rows, bytype=bytype, mix=mix,
           rolls_per_ext=R['Rolls'] / E, kills_per_ext=R['Kills'] / E, recov_per_ext=R['Recovs'] / E, dmg_per_ext=R['Damage'] / E,
           empty_n=sum(1 for t in types.values() if t not in ('Start', 'IceAttack', 'FireAttack', 'WeaponAttack')), n_sq=len(types))
json.dump(out, open('p2orig.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('total P2gem/ext', round(total, 1), 'ratio', round(total / DICE, 3), 'pool', round(pool, 1), f"{pool / total * 100:.0f}%", 'revive', round(revive, 1),
      'dice', round(rows['dice']['per_dice'], 1), 'pass', round(rows['pass']['per_dice'], 1), 'rolls', round(out['rolls_per_ext'], 3), 'empty', out['empty_n'], '/', out['n_sq'])
for t, b in sorted(bytype.items(), key=lambda x: -x[1]['per_dice']): print(t, b['n'], round(b['land'], 4), round(b['per_land'], 1), round(b['per_dice'], 2), f"{b['per_dice'] / total * 100:.1f}%")
print(mix[:8])
