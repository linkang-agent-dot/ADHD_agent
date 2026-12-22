# ⚠️ 作废（12-01）：这是 X3 黑五航海大富翁 AO102816，不是用户说的「原 P2」。表 0b 已改用 p2orig.py（P2 原版异族 28 格）。本文件和 p2_squares.json 只留档，未被引用。
# 现役黑五 P2 大富翁（AO102816 → ActvVoyage 2816 → 岛组 11）逐格蒙特卡洛 → p2_squares.json
# 现役没有可链接的真引擎（航海逻辑写在 ActivityMeta.Voyage.cs 里，和玩家/背包耦合），这里按代码逐条复刻规则做简易蒙特卡洛：
#   - 罗盘 1057 步数 RandomUtils.Next(1, MAX_STEP+1)，MAX_STEP=6（ActivityConst.cs:590）
#   - landIndex 1..24，越过 24 → 过起点：从「幸运岛+钻石岛」16 座里均匀抽 1 座，按该岛事件组独立抽 2 次（FIRST_ISLAND_REWARD_COUNT=2）
#   - 落岛：按 ActvVoyageEvent 事件组权重单抽；起始岛事件组 271 无奖励；岛等级：岛组 11 的 ExpGroup 为空、升不了级，等级 1 行和无等级行同值
#   - 神秘宝藏：藏在 3 座神秘岛之一，踩中开 1206 → Reward 2063（DropType 2 权重单抽），然后重新随机藏点
#   - 珍珠贝：场上 4 枚，放在非起点、非神秘岛上（BoxWeight 幸运 600 / 宝藏 200 / 钻石 500，不重复），踩中 +1，按 ProgressReward 组 200 发罗盘，108 后每 10 枚给 14，补满时不排除当前格
#   - 海神罗盘 1058（神秘岛 2% 出）：按「一般玩家随手用」= 随机步数再投一次
#   - 阶段奖 OtherReward 114：按罗盘使用次数（含回流和 1058），同 finalize.py 的 STAGE（只取信物，卡不计价）
import json, random, sys
sys.stdout.reconfigure(encoding='utf-8')
src = open('finalize.py', encoding='utf-8').read().split('\nout = dict(')[0]
exec(src)   # P, coin_value, value, current, STAGE

TYPES = {1: 'start', 2: 'treasure', 3: 'mystery', 4: 'gem', 5: 'lucky'}
# ActvVoyageIsland 岛组 11（df tsv 第 249~272 行，ID 1101~1124）：(IslandID, IslandType, EventGroupID, BoxWeight)
ISL = [(1, 1, 271, 0), (2, 5, 273, 600), (3, 2, 276, 200), (4, 5, 274, 600), (5, 4, 272, 500), (6, 5, 275, 600), (7, 3, 278, 0),
       (8, 5, 273, 600), (9, 2, 277, 200), (10, 5, 274, 600), (11, 4, 272, 500), (12, 5, 275, 600), (13, 3, 278, 0), (14, 5, 273, 600),
       (15, 2, 277, 200), (16, 5, 274, 600), (17, 4, 272, 500), (18, 5, 275, 600), (19, 3, 278, 0), (20, 5, 273, 600), (21, 2, 277, 200),
       (22, 5, 274, 600), (23, 4, 272, 500), (24, 5, 275, 600)]
# ActvVoyageEvent（df tsv 第 540~587 行）：组 → [(道具, 数量, 权重)]
EV = {271: [],
      272: [('1002', 150, 10000)],
      273: [('55101', 4, 200), ('55101', 2, 800), ('55100', 4, 2000), ('55100', 2, 3000), ('55100', 1, 4000)],
      274: [('11004', 3, 200), ('11003', 3, 800), ('11003', 2, 2000), ('11003', 1, 3000), ('11002', 3, 4000)],
      275: [('19003', 5, 200), ('19003', 3, 800), ('165905', 5, 2000), ('165905', 2, 3000), ('165905', 1, 4000)],
      276: [('1202', 400, 200), ('1202', 200, 800), ('1202', 85, 2000), ('1202', 55, 3000), ('1202', 30, 4000)],
      277: [('1202', 170, 200), ('1202', 85, 800), ('1202', 35, 2000), ('1202', 22, 3000), ('1202', 11, 4000)],
      278: [('1058', 1, 200), ('1202', 700, 50), ('1202', 140, 650), ('1202', 70, 1800), ('1202', 15, 2000)]}
# Reward 2063（df Reward 第 27910~27917 行）
TREASURE = [('52003', 5, 300), ('52003', 2, 1000), ('52003', 1, 1500), ('1202', 600, 500), ('1202', 250, 1200), ('1202', 125, 2500),
            ('11004', 5, 1000), ('11004', 3, 2000)]
# ActvVoyageProgressReward 组 200（df 第 7~23 行）：(NeedTime, 罗盘数)
PEARL = [(1, 5), (3, 5), (6, 5), (10, 6), (14, 6), (18, 6), (24, 7), (30, 7), (36, 7), (44, 8), (52, 8), (60, 8), (68, 9), (78, 9), (88, 10), (98, 12), (108, 14)]
FIRST = [i for i, t, g, w in ISL if t in (4, 5)]
MYST = [i for i, t, g, w in ISL if t == 3]
VALID = [(i, w) for i, t, g, w in ISL if t not in (1, 3)]
KEY = {1: 'start'}
for i, t, g, w in ISL:
    if i != 1: KEY[i] = f'{TYPES[t]}_{g}'


def pick(rng, lst):
    tot = sum(x[-1] for x in lst); r = rng.randrange(tot)
    for x in lst:
        if r < x[-1]: return x
        r -= x[-1]


def sim(runs=1000, ext=1500, seed=20261201):
    rng = random.Random(seed)
    src = {}    # 来源 → {land, items...}
    def add(k, item, q):
        d = src.setdefault(k, {}); d[item] = d.get(item, 0) + q
    tot_rolls = 0; per_player_coins = []
    for _ in range(runs):
        idx = 1; tre = rng.choice(MYST); shells = []
        def refill():
            while len(shells) < 4:
                pool = [(i, w) for i, w in VALID if i not in shells]
                shells.append(pick(rng, pool)[0])
        refill()
        pearls = 0; pidx = 0; rep = 0; bal = 0; rolls = 0; coins = 0
        stage_sig = 0; st_i = 0
        for e in range(ext):
            bal += 1
            while bal > 0:
                bal -= 1; rolls += 1
                step = rng.randint(1, 6); idx += step
                if idx > 24:
                    fid = rng.choice(FIRST); g = ISL[fid - 1][2]; add('pass', 'land', 1)
                    for _k in range(2):
                        it, q, _w = pick(rng, EV[g]); add('pass', it, q)
                        if it == '1202': coins += q
                    idx -= 24
                k = KEY[idx]; add(k, 'land', 1)
                g = ISL[idx - 1][2]
                if EV[g]:
                    it, q, _w = pick(rng, EV[g])
                    if it == '1058': bal += 1; add(k, '1058', 1)
                    else:
                        add(k, it, q)
                        if it == '1202': coins += q
                if idx == tre:
                    it, q, _w = pick(rng, TREASURE); add('treasure', it, q); add('treasure', 'land', 1)
                    if it == '1202': coins += q
                    tre = rng.choice(MYST)
                if idx in shells:
                    shells.remove(idx); pearls += 1
                    while pidx < len(PEARL) and pearls >= PEARL[pidx][0]: bal += PEARL[pidx][1]; add('pearl', '1057', PEARL[pidx][1]); pidx += 1
                    if pidx >= len(PEARL):
                        while pearls >= 108 + 10 * (rep + 1): bal += 14; add('pearl', '1057', 14); rep += 1
                    refill()
                # 阶段奖（按使用次数）
                while st_i < len(STAGE) and rolls >= STAGE[st_i][0]:
                    n, i2, q = STAGE[st_i]
                    if i2 == '52003': add('stage', '52003', q)
                    st_i += 1
        tot_rolls += rolls; per_player_coins.append(coins)
    E = runs * ext
    avg_coins = sum(per_player_coins) / runs
    coin_px = coin_value(avg_coins) / avg_coins
    def v(d): return (sum(q * P[i] for i, q in d.items() if i in P and i != '1202') + d.get('1202', 0) * coin_px) / E / 500
    rows = {k: dict(land=d.get('land', 0) / E, per_dice=v(d)) for k, d in src.items()}   # pass/treasure 的 land = 触发次数
    for r in rows.values(): r['per_land'] = r['per_dice'] / r['land'] if r['land'] else None
    total = sum(r['per_dice'] for r in rows.values())
    c = current(ext); analytic = value(c['items']) / ext / 500
    return dict(rows=rows, total=total, analytic=analytic, rolls_per_ext=tot_rolls / E, coin_px=coin_px,
                pearl_per_ext=src['pearl']['1057'] / E, m1058_per_ext=sum(d.get('1058', 0) for d in src.values()) / E,
                rolls_analytic=c['rolls'] / ext)


out = sim()
json.dump(out, open('p2_squares.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('total', round(out['total'], 4), 'analytic', round(out['analytic'], 4), f"diff {(out['total'] / out['analytic'] - 1) * 100:+.2f}%",
      'rolls/ext', round(out['rolls_per_ext'], 3), 'pearl/ext', round(out['pearl_per_ext'], 3), 'coinpx', round(out['coin_px'], 2))
for k, r in sorted(out['rows'].items(), key=lambda x: -x[1]['per_dice']):
    print(f"{k:>14} land {r['land']:.4f} perland {r['per_land'] and round(r['per_land'], 3)} perdice {r['per_dice']:.4f} {r['per_dice'] / out['total'] * 100:.1f}%")
