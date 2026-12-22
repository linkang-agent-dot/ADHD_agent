# -*- coding: utf-8 -*-
"""公会远航赛 奖励内容草案 v0.1：按价值预算（钻）把格子填成「有锚道具 × 数量」。
只用 x3_pack_rate_compare.UNIT 里有锚的常驻道具，不用节日货币、不用 52003 万能传奇信物（估值未裁定）。
"""
import sys
sys.stdout.reconfigure(encoding='utf-8')

ITEM = {  # id: (名字, 钻/个)  —— 来源 KB\方法论\tools\x3_pack_rate_compare.py UNIT
    1002: ('钻石', 1), 11004: ('1小时通用加速', 800), 19003: ('传奇技能书', 500),
    7001: ('英雄美酒', 1000), 7002: ('异国美酒', 1000), 1022: ('永生玫瑰', 472),
    55100: ('高级木板', 300), 1008: ('冒险阅历', 0.03),
}
ROT = {
    'free': [1002, 55100, 1002, 19003],
    'adv':  [1002, 11004, 19003, 7001, 1022],
    'lux':  [1002, 7001, 7002, 19003, 11004],
}
BUDGET = {'free': 7000, 'adv': 31000, 'lux': 65000}   # 20 级合计（钻）
MILESTONE = {5: 2, 10: 2, 15: 2, 20: 3}                # 里程碑级加权


def weights(n=20):
    w = [(1 + i / n) * MILESTONE.get(i, 1) for i in range(1, n + 1)]
    s = sum(w)
    return [x / s for x in w]


def fill(item, value):
    name, unit = ITEM[item]
    cnt = max(1, round(value / unit))
    if item == 1002:
        cnt = int(round(value / 50.0) * 50) or 50
    return name, cnt, cnt * unit


def track():
    w = weights()
    tot = {k: 0 for k in BUDGET}
    print('## 通行证 20 级奖励草案\n')
    print('| Lv | 免费列 | 远航列（$9.99） | 船长列（$19.99） |')
    print('|---|---|---|---|')
    for i in range(20):
        cells = []
        for k in ('free', 'adv', 'lux'):
            item = ROT[k][i % len(ROT[k])]
            if MILESTONE.get(i + 1):
                item = 1002 if k != 'free' else 11004
            n, c, v = fill(item, BUDGET[k] * w[i])
            tot[k] += v
            cells.append(f'{n}×{c:,}')
        print(f'| {i+1} | ' + ' | '.join(cells) + ' |')
    print('\n| 列 | 合计折钻 | ≈美元 | 对应价格 | ROI |\n|---|---|---|---|---|')
    print(f"| 免费 | {tot['free']:,.0f} | ${tot['free']/500:.1f} | — | — |")
    print(f"| 远航 | {tot['adv']:,.0f} | ${tot['adv']/500:.1f} | $9.99 | {tot['adv']/500/9.99:.1f}x |")
    print(f"| 船长（远航+船长两列） | {tot['adv']+tot['lux']:,.0f} | ${(tot['adv']+tot['lux'])/500:.1f} | $19.99 | {(tot['adv']+tot['lux'])/500/19.99:.1f}x |")
    print(f"| 远航→船长补差 | {tot['lux']:,.0f} | ${tot['lux']/500:.1f} | $10.00 | {tot['lux']/500/10:.1f}x |")
    print()


LADDER_BUDGET = 12000        # 青铜 12 档合计（钻）
EXTRA_TIER = 2000            # 高段位追加档每档（钻）
LADDER_ROT = [11004, 19003, 55100, 7001, 1002]


def ladder():
    w = [1 + i / 6 for i in range(12)]
    s = sum(w)
    print('## 公会奖励档内容草案（青铜 12 档；白银起追加档每档 2,000 钻）\n')
    print('| 档 | 内容 | 折钻 |\n|---|---|---|')
    tot = 0
    for i in range(12):
        n, c, v = fill(LADDER_ROT[i % len(LADDER_ROT)], LADDER_BUDGET * w[i] / s)
        tot += v
        print(f'| {i+1} | {n}×{c:,} | {v:,.0f} |')
    print(f'\n青铜 12 档合计 {tot:,.0f} 钻 ≈ ${tot/500:.1f}\n')


RANK_P = [('第 1 名', 3000), ('第 2~3 名', 2000), ('第 4~10 名', 1200), ('第 11~30 名', 600), ('第 31 名起（功勋 ≥350）', 300)]
RANK_U = [('第 1 名', 2500), ('第 2 名', 1500), ('第 3 名起', 800)]
LEAGUE_MUL = [('青铜', 1.0), ('白银', 1.2), ('黄金', 1.4), ('史诗', 1.7), ('传说', 2.0)]


def rank():
    print('## 组内名次奖预算（钻，按段位乘系数）\n')
    print('| 榜 | 名次 | ' + ' | '.join(n for n, _ in LEAGUE_MUL) + ' |')
    print('|---|---|' + '---|' * len(LEAGUE_MUL))
    for tag, rows in (('个人榜', RANK_P), ('公会榜（发给首个公会=本会的成员）', RANK_U)):
        for r, v in rows:
            print(f'| {tag} | {r} | ' + ' | '.join(f'{v*m:,.0f}' for _, m in LEAGUE_MUL) + ' |')
    print()


COIN_RATE = 0.5   # 1 功勋币 ≈ 0.5 钻（功勋币 = 个人功勋 1:1 自动发放，不扣功勋、不影响排名）
SHOP = [  # (道具, 价格(币), 本期限购, 说明)
    (19003, None, 0, '不限购'), (11004, None, 0, '不限购'), (55100, None, 0, '不限购'),
    (7001, None, 5, ''), (1002, None, 3, '钻石×500 一份'),
]


def shop():
    print('## 功勋商店草案（1 币 ≈ 0.5 钻；价格 = 道具折钻 ÷ 0.5）\n')
    print('| 货架 | 价格（功勋币） | 本期限购 | 说明 |\n|---|---|---|---|')
    for item, _, lim, note in SHOP:
        name, unit = ITEM[item]
        if item == 1002:
            name, unit = '钻石×500', 500
        print(f'| {name} | {unit/COIN_RATE:,.0f} | {lim or "不限"} | {note} |')
    print('| 顶级外显碎片（P5 定了再填） | 4,000 | 1 | 比青铜零氪满勤（≈2,700）高 ≈45%，通行证满勤还要再买 1 次，或连攒两期 |')
    print()


if __name__ == '__main__':
    shop()
    track()
    ladder()
    rank()
