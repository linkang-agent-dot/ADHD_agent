# -*- coding: utf-8 -*-
"""公会远航赛 奖励正式内容 v1.0（替代 rewards_v01 的草案格子）。
节奏：照 P2 帮派运动会线上实际 —— 两周一期、每期 5 天（P2 数仓 union_competition_buy_chance 07-21/08-04/08-18/09-01/09-15 五期）。
结构：照 P2「奖励数值设计42调整」的奖励角色，换成 X3 有 UNIT 锚的常驻道具；每格数量由格子预算 ÷ 单价算出。
预算（钻）沿用 12 方案：通行证免费 8,600 / 远航 31,350 / 船长 65,000；公会档青铜 12,150 + 追加档每档 2,000；名次奖见 RANK_*。
约束：每列裸钻石 ≤ 25%。
"""
import sys
sys.stdout.reconfigure(encoding='utf-8')

ITEM = {  # id: (名字, 钻/个)  来源 KB\方法论\tools\x3_pack_rate_compare.py UNIT
    1002: ('钻石', 1), 11004: ('1小时通用加速', 800), 19003: ('传奇技能书', 500),
    7001: ('英雄美酒', 1000), 7002: ('异国美酒', 1000), 1022: ('永生玫瑰', 472),
    55100: ('高级木板', 300), 55102: ('保护液', 1000), 1008: ('冒险阅历', 0.03),
    1142: ('驯养经验', 0.03), 160005: ('Ⅰ阶船只船舱蓝图', 500), 160009: ('Ⅰ阶船只火炮蓝图', 500),
    52003: ('万能传奇信物', 1000),
}
ROLE = {1002: '硬通货', 11004: '加速', 19003: '英雄养成', 7001: '招募', 7002: '招募', 1022: '约会',
        55100: '船只', 55102: '船只', 1008: '英雄养成', 1142: '海妖', 160005: '船只', 160009: '船只', 52003: '核心大奖'}
MILESTONE = {5: 2, 10: 2, 15: 2, 20: 3}

# 每一级放什么（第二个道具可选，按 0.6/0.4 分预算）
SCHED = {
    'free': [[1008], [1142], [1002], [55100], [19003], [1008], [1142], [1002], [55100], [19003, 1008],
             [1008], [1142], [1002], [55100], [19003, 1142], [1008], [1142], [1002], [55100], [7001, 1008]],
    'adv': [[11004], [7001], [19003], [1142], [55100, 1002], [160005], [11004], [7001], [19003], [7001, 1002],
            [1142], [160009], [11004], [19003], [7001, 1002], [55100], [11004], [1142], [19003], [7001, 1002]],
    'lux': [[7001], [11004], [19003], [55102], [52003, 1002], [7002], [1142], [11004], [19003], [52003, 1002],
            [7001], [55102], [7002], [11004], [52003, 1002], [19003], [7001], [1142], [55102], [52003, 1002]],
}
BUDGET = {'free': 8600, 'adv': 31350, 'lux': 65000}


def weights(n=20):
    w = [(1 + i / n) * MILESTONE.get(i, 1) for i in range(1, n + 1)]
    s = sum(w)
    return [x / s for x in w]


def cnt(item, value):
    unit = ITEM[item][1]
    if item == 1002:
        return max(50, int(round(value / 50.0) * 50))
    if unit < 1:
        return max(1000, int(round(value / unit / 1000.0) * 1000))
    return max(1, round(value / unit))


def fill_cell(items, value):
    split = [1.0] if len(items) == 1 else [0.6, 0.4]
    out = []
    for it, sh in zip(items, split):
        c = cnt(it, value * sh)
        out.append((it, c, c * ITEM[it][1]))
    return out


def fmt(cell):
    return ' + '.join(f'{ITEM[i][0]}×{c:,}' for i, c, _ in cell)


def track():
    w = weights()
    tot = {k: 0 for k in BUDGET}
    role = {k: {} for k in BUDGET}
    rows = []
    for lv in range(20):
        r = []
        for k in ('free', 'adv', 'lux'):
            cell = fill_cell(SCHED[k][lv], BUDGET[k] * w[lv])
            for i, c, v in cell:
                tot[k] += v
                role[k][ROLE[i]] = role[k].get(ROLE[i], 0) + v
            r.append(cell)
        rows.append(r)
    print('## 一、通行证 20 级（按个人功勋升级；全段位共用）\n')
    print('| Lv | 累计功勋 | 免费 | 远航（$9.99） | 船长（$19.99） |')
    print('|---|---|---|---|---|')
    need = [100, 250, 400, 550, 700, 850, 1000, 1200, 1400, 1600, 1850, 2100, 2350, 2600, 2900, 3150, 3450, 3700, 4000, 4400]
    for lv, r in enumerate(rows):
        extra = ' + 「远航船长」头像框' if lv == 19 else ''
        b = '**' if (lv + 1) in MILESTONE else ''
        print(f'| {b}{lv+1}{b} | {need[lv]:,} | {fmt(r[0])} | {fmt(r[1])} | {fmt(r[2])}{extra} |')
    print('\n| 列 | 合计折钻 | ≈美元 | 价格 | ROI | 钻石占比 | 构成 |')
    print('|---|---|---|---|---|---|---|')
    for k, name, price in (('free', '免费', None), ('adv', '远航', 9.99), ('lux', '船长列', None)):
        d = role[k].get('硬通货', 0) / tot[k] * 100
        comp = ' · '.join(f'{a} {b/tot[k]*100:.0f}%' for a, b in sorted(role[k].items(), key=lambda x: -x[1]))
        roi = f'{tot[k]/500/price:.1f}x' if price else '—'
        print(f"| {name} | {tot[k]:,.0f} | ${tot[k]/500:.1f} | {'$'+str(price) if price else '—'} | {roi} | {d:.0f}% | {comp} |")
    s = tot['adv'] + tot['lux']
    print(f"| 船长通行证（远航+船长两列） | {s:,.0f} | ${s/500:.1f} | $19.99 | {s/500/19.99:.1f}x | — | — |")
    print(f"| 远航升船长（补 $10） | {tot['lux']:,.0f} | ${tot['lux']/500:.1f} | $10.00 | {tot['lux']/500/10:.1f}x | — | — |\n")
    return tot


LADDER = [  # (公会分, 个人下限, [道具])
    (2500, 0, [1008]), (6000, 0, [1142]), (10000, 175, [19003]), (14000, 175, [11004]),
    (19000, 350, [1142]), (24000, 350, [19003]), (30000, 525, [7001]), (36000, 525, [160005]),
    (42000, 875, [11004, 1002]), (50000, 875, [7001, 1008]), (60000, 1200, [55102, 1142]), (70000, 1200, [52003, 1002])]
EXTRA = [  # 高段位追加档：(公会分, 个人下限, 段位起, [道具])，每档 2,000 钻
    (80000, 1200, '白银', [7001]), (92000, 1400, '黄金', [52003, 11004]), (110000, 1400, '史诗', [7002, 19003]),
    (128000, 1600, '传说', [55102, 7001]), (150000, 1600, '传说', [52003, 7001])]
LADDER_BUDGET = 12150


def ladder():
    w = [1 + i / 6 for i in range(12)]
    s = sum(w)
    print('## 二、公会奖励档（双门槛：公会分 + 个人功勋下限；发给每个达标成员）\n')
    print('| 档 | 公会分 | 个人功勋下限 | 奖励 | 折钻 |')
    print('|---|---|---|---|---|')
    tot = 0
    for i, (sc, lock, items) in enumerate(LADDER):
        cell = fill_cell(items, LADDER_BUDGET * w[i] / s)
        v = sum(x[2] for x in cell)
        tot += v
        print(f'| {i+1} | {sc:,} | {lock:,} | {fmt(cell)} | {v:,.0f} |')
    for j, (sc, lock, lg, items) in enumerate(EXTRA):
        cell = fill_cell(items, 2000)
        print(f'| {13+j}（{lg}起） | {sc:,} | {lock:,} | {fmt(cell)} | {sum(x[2] for x in cell):,.0f} |')
    print(f'\n青铜 12 档合计 {tot:,.0f} 钻 ≈ ${tot/500:.1f}；白银 +1 档、黄金 +2、史诗 +3、传说 +5（每档 2,000 钻）。\n')


LEAGUES = [('青铜', 1.0), ('白银', 1.2), ('黄金', 1.4), ('史诗', 1.7), ('传说', 2.0)]
RANK_P = [('1', 3000), ('2~3', 2000), ('4~10', 1200), ('11~30', 600), ('31~100', 300)]
RANK_U = [('1', 2500), ('2', 1500), ('3 起', 800)]
# 个人榜：钻石 25% + 1h 加速 35% + 冒险阅历 20% + （史诗/传说）万能传奇信物 20%，否则英雄美酒 20%
# 公会榜：英雄美酒 40% + 1h 加速 30% + 驯养经验 30%


def mix(value, parts):
    """按份额分预算；某道具分到的钱不够 0.7 个就不放，钱挪给最后一个可拆分道具（钻石/经验）。"""
    keep, spare = [], 0.0
    for it, sh in parts:
        v = value * sh
        if ITEM[it][1] >= 100 and it != 1002 and v < ITEM[it][1] * 0.7:
            spare += v
        else:
            keep.append([it, v])
    div = next((k for k in reversed(keep) if ITEM[k[0]][1] < 100 or k[0] == 1002), keep[-1])
    div[1] += spare
    out = []
    for it, v in keep:
        c = cnt(it, v)
        out.append((it, c, c * ITEM[it][1]))
    return out


def rank():
    print('## 三、组内名次奖（活动结束邮件；按组内名次，每段位一套）\n')
    print('### 个人榜（本组所有公会的参赛成员混排；功勋 ≥350 才上榜）\n')
    print('| 名次 | ' + ' | '.join(n for n, _ in LEAGUES) + ' |')
    print('|---|' + '---|' * len(LEAGUES))
    for r, v in RANK_P:
        cells = []
        for lg, m in LEAGUES:
            top = 52003 if lg in ('史诗', '传说') else 7001
            cell = mix(v * m, [(top, .20), (11004, .35), (1002, .25), (1008, .20)])
            cells.append(f'{fmt(cell)}（{sum(x[2] for x in cell):,.0f}）')
        print(f'| {r} | ' + ' | '.join(cells) + ' |')
    print('\n### 公会榜（发给首个公会 = 本会的成员，每人一份）\n')
    print('| 名次 | ' + ' | '.join(n for n, _ in LEAGUES) + ' |')
    print('|---|' + '---|' * len(LEAGUES))
    for r, v in RANK_U:
        cells = []
        for _, m in LEAGUES:
            cell = mix(v * m, [(7001, .40), (11004, .30), (1142, .30)])
            cells.append(f'{fmt(cell)}（{sum(x[2] for x in cell):,.0f}）')
        print(f'| {r} | ' + ' | '.join(cells) + ' |')
    print()


if __name__ == '__main__':
    track()
    ladder()
    rank()
