# -*- coding: utf-8 -*-
"""README 里的关键数字必须等于 gt.json（渲染值 ≠ JSON = 报告改漏了）"""
import json, io, os
D = os.path.dirname(os.path.abspath(__file__))
g = json.load(io.open(os.path.join(D, 'gt.json'), encoding='utf-8'))
md = io.open(os.path.join(D, 'README.md'), encoding='utf-8').read()
f = lambda x: f'{x:,}' if isinstance(x, int) else (str(int(x)) if float(x).is_integer() else str(x))
chk = [
    f(g['pop']['wau']), f(g['pop']['core']), f(g['pop']['holders_in_core']), f(g['pop']['holders_in_wau']),
    f(g['pop']['holders_all']), f(g['pop']['stable']),
    f(g['coll_core']['p50']), f(g['coll_core']['p75']), f(g['coll_holders']['p50']),
    f(g['full_book']['holders']), f(g['full_book']['core']),
    f(g['pack_week']['近7天登录6-7天']['all_packs']['p50']), f(g['pack_week']['近7天登录6-7天']['all_packs']['p75']),
    f(g['pack_week']['近7天登录6-7天']['all_packs']['p90']),
    f(g['channels']['total4w']), f(g['coin']['in4w']), f(g['coin']['out4w']), str(g['coin']['spend_rate']),
    f(int(g['dailypack']['rev'])), f(int(g['dailypack']['total_rev'])), str(g['dailypack']['share']),
    f(g['social']['wish']), f(g['social']['core_recv']), f(g['sim']['n_calib']), f(g['sim']['core_life_packs']['p50']),
]
for r in g['groups']:
    chk += [f(r['comp']), str(r['rate_core'])]
for r in g['channels']['rows']:
    chk += [f(r['qty4w']), str(r['share'])]
for r in g['R_stable']:
    chk += [str(r['full_rate']), f(r['opened_wk_p50'])]
for r in g['seg_age']:
    chk += [f(r['n']), str(r['rate'])]
bad = [x for x in chk if x not in md]
print('checked', len(chk), 'missing', bad)
