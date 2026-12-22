# -*- coding: utf-8 -*-
"""把 12/13 数值方案灌进 UI 交互稿 prototype.js 的 NUMBERS 标记区。

只 import 读取 数值/*.py（另一会话在维护，别改那边），生成 JS 常量块替换
prototype.js 里 `// @@NUMBERS:BEGIN` … `// @@NUMBERS:END` 之间的内容。
数值方案改了 → 重跑本脚本 → python build_clean.py 即可同步交互稿。

用法：python export_numbers.py [prototype.js 路径]
"""
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
NUM = os.path.join(os.path.dirname(HERE), '数值')
sys.path.insert(0, NUM)

import tasks_v01 as T  # noqa: E402
import model_v01 as M  # noqa: E402
import rewards_v01 as R  # noqa: E402  （功勋商店仍用 v01）
import rewards_v02 as R2  # noqa: E402  （通行证/公会档/名次奖 = 14 奖励内容 v1.0）

PROTO = sys.argv[1] if len(sys.argv) > 1 else r'C:/x3-project/AIDocs/alliance/mobilization/prototype.js'

# ---- 段位表：12 §三（model_v01 只存了 use，其余字段是 12 文档里的表，改了要同步这里）----
LEAGUE_DOC = [
    # upRank, upScore, downRank, downScore, groupMin, aSlots
    (999, 40000, 0, 0, 1, 17),
    (1, 55000, 1, 15000, 2, 21),
    (1, 65000, 1, 20000, 2, 25),
    (1, 75000, 1, 25000, 2, 29),
    (0, 0, 1, 30000, 2, 29),
]
# ---- 公会奖励追加档：12 §四（每档 2,000 钻，草案=英雄美酒×2）----
EXTRA = {1: [(80000, 1200)], 2: [(80000, 1200), (92000, 1400)],
         3: [(80000, 1200), (92000, 1400), (110000, 1400)],
         4: [(80000, 1200), (92000, 1400), (110000, 1400), (128000, 1500), (150000, 1500)]}
LADDER_SCORE = [2500, 6000, 10000, 14000, 19000, 24000, 30000, 36000, 42000, 50000, 60000, 70000]
LADDER_MERIT = [0, 0, 175, 175, 350, 350, 525, 525, 875, 875, 1200, 1200]
TITLE_DOC = [[350, 1050, 2050, 3000, 3950], [350, 1050, 2050, 3000, 3950], [400, 1100, 2200, 3200, 4200],
             [400, 1150, 2300, 3400, 4450], [450, 1250, 2450, 3600, 4750]]


def cell(name, cnt):
    return f'{name} ×{cnt:,}'


def leagues():
    out = []
    for (name, use, *_), (ur, us, dr, ds, gm, sl) in zip(M.LEAGUES, LEAGUE_DOC):
        out.append(dict(name=name, use=use, aSlots=sl, upRank=ur, upScore=us, downRank=dr,
                        downScore=ds if dr else 999999, groupMin=gm,
                        reward=f'{12 + len(EXTRA.get(len(out), []))} 档公会奖励 · 组内名次奖（个人榜 / 公会榜）'))
    return out


def ladder():
    w = [1 + i / 6 for i in range(12)]
    s = sum(w)
    base = [dict(score=sc, merit=lk, item=R2.fmt(R2.fill_cell(items, R2.LADDER_BUDGET * w[i] / s)).replace('×', ' ×'))
            for i, (sc, lk, items) in enumerate(R2.LADDER)]
    names = [n for n, _ in R2.LEAGUES]
    per = []
    for lg in range(5):
        extra = [dict(score=sc, merit=lk, item=R2.fmt(R2.fill_cell(items, 2000)).replace('×', ' ×'))
                 for sc, lk, start, items in R2.EXTRA if names.index(start) <= lg]
        per.append([dict(id=f'r{i+1}', name=f'第 {i+1} 档', **r) for i, r in enumerate(base + extra)])
    return per


def pass_track():
    w = R2.weights()
    rows = []
    for i in range(20):
        row = {'need': M.PASS_TRACK[i]}
        for k in ('free', 'adv', 'lux'):
            row[k] = R2.fmt(R2.fill_cell(R2.SCHED[k][i], R2.BUDGET[k] * w[i])).replace('×', ' ×')
        if i == 19:
            row['lux'] += ' + 「远航船长」头像框'
        rows.append(row)
    return rows


def rank_items():
    out = {'p': [], 'u': []}
    for lg, m in R2.LEAGUES:
        top = 52003 if lg in ('史诗', '传说') else 7001
        out['p'].append([[r, R2.fmt(R2.mix(v * m, [(top, .20), (11004, .35), (1002, .25), (1008, .20)])).replace('×', ' ×')] for r, v in R2.RANK_P])
        out['u'].append([[r, R2.fmt(R2.mix(v * m, [(7001, .40), (11004, .30), (1142, .30)])).replace('×', ' ×')] for r, v in R2.RANK_U])
    return out


ICON = {'SLG消耗': 'speed', '道具消耗': 'pack', '活跃': 'task', '酒馆经营': 'collect', '海妖': 'hunt',
        '公会社交': 'aid', '战力': 'power', '消费': 'pack'}


def task_pool():
    b = T.build()
    out = []
    for x in b:
        num = re.search(r'([0-9][0-9,]*)', x['name'])
        goal = int(num.group(1).replace(',', '')) if num else 1
        out.append(dict(name=x['cat'], desc=x['name'], icon=ICON.get(x['cat'], 'task'), q=x['q'], pts=x['pts'],
                        goal=goal, pools=['p' if p == '个人' else 'a' for p in x['pools']]))
    for usd, _tt, q, pts, _w in T.C_TASKS:
        out.append(dict(name='消费任务', desc=f'单笔购买 ${usd} 及以上礼包', icon='pack', q=q, pts=pts, goal=1,
                        pools=['p', 'a'], pay=True))
    return out


def shares():
    res = {}
    for key, pool in (('p', '个人'), ('a', '公会')):
        qs = T.Q_SHARE[pool]
        tot = sum(qs.values())
        res[key] = {str(q): round(v / tot * (1 - T.C_SHARE) * 100) for q, v in qs.items()}
        res[key]['pay'] = round(T.C_SHARE * 100)
    return res


def shop():
    out = []
    for item, _, lim, _note in R.SHOP:
        name, unit = R.ITEM[item]
        if item == 1002:
            name, unit = '钻石 ×500', 500
        out.append(dict(name=name, price=int(unit / R.COIN_RATE), limit=lim))
    out.append(dict(name='顶级外显碎片', price=4000, limit=1))
    return out


def js(name, val):
    return f'  const {name} = ' + json.dumps(val, ensure_ascii=False, separators=(',', ':')) + ';'


block = '\n'.join([
    '  // @@NUMBERS:BEGIN（export_numbers.py 自动生成，别手改；源=12/13 数值方案 + 14 奖励内容 v1.0 + 数值/*.py）',
    js('LEAGUES', leagues()),
    js('LADDER', ladder()),
    js('PASS_TRACK', pass_track()),
    js('TITLE_NAMES', M.TITLE_NAMES),
    js('TITLE_NEED', TITLE_DOC),
    js('BUY_PRICES', M.BUY_PRICES),
    js('TASK_POOL', task_pool()),
    js('TASK_TIME', {str(k): v for k, v in T.TIME.items()}),
    js('POOL_SHARE', shares()),
    js('REFRESH', {'p': 5, 'a': 60}),
    js('ACTIVE_TIERS', [[int(a * 100), int(b * 100)] for a, b in M.ACTIVE_TIERS]),
    js('RANK_ITEMS', rank_items()),
    js('SHOP', shop()),
    '  // @@NUMBERS:END',
])
assert '\\' not in block, 'JS 块里不能有反斜杠（build_clean.py 用 re.sub 注入）'

src = open(PROTO, encoding='utf-8').read()
pat = re.compile(r'  // @@NUMBERS:BEGIN.*?// @@NUMBERS:END', re.S)
if not pat.search(src):
    sys.exit('prototype.js 里没有 @@NUMBERS 标记区')
src = pat.sub(lambda m: block, src)
tmp = PROTO + '.tmp'
open(tmp, 'w', encoding='utf-8', newline='\n').write(src)
os.replace(tmp, PROTO)
print(f'OK · 任务池 {len(task_pool())} 条 · 通行证 {len(pass_track())} 级 · 段位 {len(leagues())} 行 → {PROTO}')
