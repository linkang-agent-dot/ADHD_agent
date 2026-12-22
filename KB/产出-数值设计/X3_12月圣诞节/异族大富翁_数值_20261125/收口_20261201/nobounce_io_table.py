# 异族大富翁一期（无返骰重构）· 投入表 + 养成线产出表（12-10）
# 读 nobounce_p1.py 跑出的六条路径结果（runs/nbv_final_path_*.json + nobounce_p1.json），
# 代币 1202 按集市「价值优先」逐档兑成养成道具（同 finalize.coin_value 口径），输出 md 表。
# 用法：python -X utf8 nobounce_io_table.py > 无返骰重构_投入与养成产出_20261210.md
import json, statistics as st, sys
sys.stdout.reconfigure(encoding='utf-8')
exec(open('finalize.py', encoding='utf-8').read().split('\nout = dict(')[0])   # P, SHELF_VALUE, value, coin_value, PATHS
RUNS = 'E:/X3Worktrees/mm-sim-20261201/runs/'
O = json.load(open('nobounce_p1.json', encoding='utf-8'))
NAME = {'165905': '材料袋', '55100': '高级木板', '55101': '神秘金属', '11002': '5分钟加速', '11003': '30分钟加速', '11004': '1小时加速',
        '19003': '传奇技能书', '1002': '钻石', '52003': '万能传奇信物'}
ORDER = ['52003', '19003', '55101', '55100', '165905', '11002', '11003', '11004', '1002']


def exchange(coins):
    got, left = {}, coins
    for i, c, lim, _ in sorted(SHELF_VALUE, key=lambda s: -P[s[0]] / s[1]):
        n = min(lim, int(left // c)); left -= n * c
        if n: got[i] = got.get(i, 0) + n
    return got, left


rows = []
for p in PATHS:
    k = p['key']; r = json.load(open(RUNS + f'nbv_final_path_{k}.json', encoding='utf-8')); it = dict(r['Final']['ItemsMean'])
    pr = O['paths'][k]; tier_sig = pr['signets'] - it.get('52003', 0)
    coins = it.pop('1202', 0); mk, left = exchange(coins)
    direct = dict(it); direct['52003'] = it.get('52003', 0) + tier_sig
    total = {i: direct.get(i, 0) + mk.get(i, 0) for i in ORDER}
    rows.append(dict(p=p, direct=direct, mk=mk, coins=coins, left=left, total=total, cards=pr['cards'], kills=pr['kills'], val=pr['value_usd'],
                     kill_sig=it.get('52003', 0), tier_sig=tier_sig))

print('# 异族大富翁 · 一期无返骰重构：投入表 + 养成线产出（2026-12-10）\n')
print('> 数据：`nobounce_p1.py` 真引擎每条路径 1,000 人均值；代币 1202 按集市「价值优先」兑换（技能书→木板→信物→金属→30 分钟加速，同 12-01 口径）。生成脚本 `nobounce_io_table.py`。')
print('> 价值口径：官方快照价本，500 钻 = $1；不计纪念卡、皮肤、礼包直给的钻石 / VIP。\n')
print('## 1. 投入表\n')
print('|路径|实付|外部骰|每 $ 骰数|指定骰|骰子来源|')
print('|---|---|---|---|---|---|')
for x in rows:
    p = x['p']; print(f"|{p['name']}|${p['usd']:,.2f}|{p['dice']:,}|{(p['dice'] / p['usd']) if p['usd'] else 0:.2f}|{p['spec']}|{p['buy']}|")
print('\n## 2. 养成线产出（玩法直出 + 代币兑换，合计）\n')
print('|道具|' + '|'.join(x['p']['name'] for x in rows) + '|')
print('|---|' + '---|' * len(rows))
for i in ORDER:
    print(f'|{NAME[i]}|' + '|'.join(f"{x['total'][i]:,.0f}" if x['total'][i] >= 10 else f"{x['total'][i]:.1f}" for x in rows) + '|')
print('|加速合计（小时）|' + '|'.join(f"{(x['total']['11002'] * 5 + x['total']['11003'] * 30 + x['total']['11004'] * 60) / 60:,.0f}" for x in rows) + '|')
print('|纪念卡（伤害档）|' + '|'.join(f"{x['cards']:.1f}" for x in rows) + '|')
print('|击杀数|' + '|'.join(f"{x['kills']:.0f}" for x in rows) + '|')
print('\n## 3. 产出从哪来 / 值多少\n')
print('|路径|总价值|ROI|信物：击杀 / 伤害档 / 集市|代币总数 → 兑完剩余|')
print('|---|---|---|---|---|')
for x in rows:
    p = x['p']; roi = f"{x['val'] / p['usd']:.2f}×" if p['usd'] else '—'
    print(f"|{p['name']}|${x['val']:,.0f}|{roi}|{x['kill_sig']:.1f} / {x['tier_sig']:.1f} / {x['mk'].get('52003', 0)}|{x['coins']:,.0f} → {x['left']:,.0f}|")
print('\n按价值拆分（$）：\n')
print('|路径|信物|技能书|金属|木板|材料袋|加速|钻石|')
print('|---|---|---|---|---|---|---|---|')
for x in rows:
    t = x['total']; v = lambda i: t[i] * P[i] / 500
    print(f"|{x['p']['name']}|{v('52003'):,.0f}|{v('19003'):,.0f}|{v('55101'):,.0f}|{v('55100'):,.0f}|{v('165905'):,.0f}|{v('11002') + v('11003') + v('11004'):,.0f}|{v('1002'):,.0f}|")
