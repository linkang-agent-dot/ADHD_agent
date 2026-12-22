# 异族大富翁（无返骰重构）vs 老大富翁（黑五 P2 现役 AO102816）· 集市实际兑换对比（12-10）
# 两边集市货架、价格完全一样（异族照抄 1359），差别只在「每个外部骰能挣多少代币」。
# 新：nobounce_p1.py 真引擎六条路径（runs/nbv_final_path_*.json）；老：finalize.current() 现役均匀命中模型（同骰数、含珍珠贝返罗盘）。
# 输出：代币收入、每外部骰代币、每件货架折合几颗外部骰、两种逛法（价值优先 / 卡优先）实际换到什么。
# 用法：python -X utf8 market_compare.py > 集市兑换_新老对比_20261210.md
import json, sys
sys.stdout.reconfigure(encoding='utf-8')
exec(open('finalize.py', encoding='utf-8').read().split('\nout = dict(')[0])   # P, SHELF_VALUE, CARD_SHELF, coin_value, market, current, PATHS
RUNS = 'E:/X3Worktrees/mm-sim-20261201/runs/'
NAME = {'19003': '传奇技能书', '55100': '高级木板', '52003': '万能传奇信物', '55101': '神秘金属', '11003': '30分钟加速'}


def basket(coins):
    got, left = [], coins
    for i, c, lim, nm in sorted(SHELF_VALUE, key=lambda s: -P[s[0]] / s[1]):
        n = min(lim, int(left // c)); left -= n * c
        got.append((i, n, lim))
    return got


rows = []
for p in PATHS:
    new = json.load(open(RUNS + f"nbv_final_path_{p['key']}.json", encoding='utf-8'))['Final']['ItemsMean'].get('1202', 0)
    old = current(p['dice'], p['spec'])['items'].get('1202', 0)
    rows.append(dict(p=p, new=new, old=old))

print('# 集市兑换：异族大富翁（无返骰）vs 老大富翁（黑五 P2 现役）（2026-12-10）\n')
print('> 两边货架和价格一模一样（异族照抄黑五 P2 集市 1359），所以比的是「同样花的骰子，代币挣得多不多、最后换到什么」。')
print('> 新 = 真引擎每条路径 1,000 人；老 = 12-01 起一直用的现役均匀命中模型（含珍珠贝返罗盘），同外部骰数。异族按 12-01 拍板的 ×0.8 档设计，本来就比现役少约 20%。脚本 `market_compare.py`。\n')
print('## 1. 代币收入\n')
print('|路径|外部骰|异族代币|老大富翁代币|异族 / 老|异族 每骰代币|老 每骰代币|异族 代币均价（钻/币）|老 代币均价|')
print('|---|---|---|---|---|---|---|---|---|')
for x in rows:
    d = x['p']['dice']
    print(f"|{x['p']['name']}|{d:,}|{x['new']:,.0f}|{x['old']:,.0f}|{x['new'] / x['old']:.0%}|{x['new'] / d:.1f}|{x['old'] / d:.1f}|"
          f"{coin_value(x['new']) / x['new']:.2f}|{coin_value(x['old']) / x['old']:.2f}|")
print('\n## 2. 每件货架折合多少外部骰（价格 ÷ 每骰代币，按中大额·一般的收入速度）\n')
m = next(x for x in rows if x['p']['key'] == 'midgen'); rn, ro = m['new'] / m['p']['dice'], m['old'] / m['p']['dice']
print('|货架|价格（币）|限购|异族：几骰换一件|老：几骰换一件|买满限购 异族 / 老（骰）|')
print('|---|---|---|---|---|---|')
for i, c, lim, nm in sorted(SHELF_VALUE, key=lambda s: -P[s[0]] / s[1]):
    full = f"{c * lim / rn:,.0f} / {c * lim / ro:,.0f}" if lim < 10**8 else '不限'
    print(f"|{nm}|{c:,}|{lim if lim < 10**8 else '不限'}|{c / rn:.1f}|{c / ro:.1f}|{full}|")
for c, lim in CARD_SHELF:
    print(f"|纪念卡|{c:,}|{lim}|{c / rn:.1f}|{c / ro:.1f}|{c * lim / rn:,.0f} / {c * lim / ro:,.0f}|")
print('\n## 3. 实际换到什么\n')
print('**价值优先**（先换最划算的：技能书 → 木板 → 信物 → 金属 → 加速）：\n')
print('|路径|' + '|'.join(f'{NAME[i]} 异族 / 老' for i, _, _, _ in sorted(SHELF_VALUE, key=lambda s: -P[s[0]] / s[1])) + '|代币价值 异族 / 老|')
print('|---|' + '---|' * (len(SHELF_VALUE) + 1))
for x in rows:
    bn, bo = basket(x['new']), basket(x['old'])
    print(f"|{x['p']['name']}|" + '|'.join(f"{a[1]:,} / {b[1]:,}" for a, b in zip(bn, bo)) + f"|${coin_value(x['new']) / 500:,.0f} / ${coin_value(x['old']) / 500:,.0f}|")
print('\n**卡优先**（先把 22 张纪念卡换满，剩下的再换别的）：\n')
print('|路径|纪念卡 异族 / 老|换完卡剩余代币 异族 / 老|')
print('|---|---|---|')
for x in rows:
    a, b = market(x['new']), market(x['old'])
    print(f"|{x['p']['name']}|{a['card_first_cards']} / {b['card_first_cards']}|{a['card_first_left']:,.0f} / {b['card_first_left']:,.0f}|")
