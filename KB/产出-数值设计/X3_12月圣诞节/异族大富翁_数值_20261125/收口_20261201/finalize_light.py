# 四档（维持原值 / ×0.8 / ×0.7 / ×0.5）真跑结果 → light.json（钓鱼式数值表的数据源）
# 估值函数直接取 finalize.py 的定义段（同一价本、同一集市、同一现役解析模型），不复制改写
import json, statistics as st, sys
sys.stdout.reconfigure(encoding='utf-8')
src = open('finalize.py', encoding='utf-8').read().split('\nout = dict(')[0]
exec(src)   # → W, PATHS, P, market, value, current, ACH_K ...

VAR = [('base', 'B', [4, 6, 4, 10, 6, 0, 10]), ('x08', 'x08', [3, 5, 3, 8, 5, 0, 8]),
       ('x07', 'x07', [3, 4, 3, 7, 4, 0, 7]), ('half', 'half', [2, 3, 2, 5, 3, 0, 5])]
T = [300, 1000, 2200, 4400, 6300, 9500, 11100]; CARD = [0, 0, 2, 2, 2, 2, 0]
BANDS = [(0, 50), (50, 150), (150, 300), (300, 700), (700, 1000), (1000, 1500)]
NAMES = {'52003': '信物', '1202': '代币', '165905': '材料袋', '55100': '木板', '11002': '5分钟加速', '11003': '30分钟加速',
         '11004': '1小时加速', '19003': '技能书', '55101': '神秘金属', '1002': '钻石'}


def top_items(A, B, span):
    """本段（每人）拿到的东西，按价值排序取前 3：(名字, 本段数量, 占本段价值比例)"""
    d = {k: B.get(k, 0) - A.get(k, 0) for k in NAMES}
    v = {k: (coin_value(B.get('1202', 0)) - coin_value(A.get('1202', 0))) if k == '1202' else q * P[k] for k, q in d.items()}
    tot = sum(v.values())
    return [(NAMES[k], d[k], v[k] / tot) for k in sorted(v, key=lambda k: -v[k])[:3]]


out = dict(paths={}, bands={})
for fx, key, sig in VAR:
    V = dict(T=T, sig=sig, card=CARD)
    rows = []
    for p in PATHS:
        r = json.load(open(W + f"{key}_path_{p['key']}.json", encoding='utf-8'))
        F = r['Final']['Runs']; items = dict(r['Final']['ItemsMean'])
        dr = [dmg_rewards(x['Damage'], V) for x in F]
        items['52003'] = items.get('52003', 0) + st.mean(x[0] for x in dr)
        v = value(items); c = current(p['dice'], p['spec'], 1.0); vc = value(c['items'])
        m = market(items.get('1202', 0))
        rows.append(dict(key=p['key'], name=p['name'], usd=p['usd'], dice=p['dice'], value_usd=v / 500,
                         roi=(v / 500 / p['usd']) if p['usd'] else None, cur_value_usd=vc / 500,
                         cur_roi=(vc / 500 / p['usd']) if p['usd'] else None, vs_cur=v / vc - 1,
                         signets=items['52003'], game_cards=st.mean(x[1] for x in dr), coins=items.get('1202', 0),
                         market_cards=m['card_first_cards'], cur_signets=c['signets'], cur_cards=c['cards']))
    out['paths'][fx] = rows
    cv = json.load(open(W + f'{key}_curve.json', encoding='utf-8')); CP = {c['External']: c for c in cv['Checkpoints']}

    def state(e):
        if e == 0: return dict(items={}, cards=0, kills=0)
        c = CP[e]; items = dict(c['ItemsMean']); dr = [dmg_rewards(d, V) for d in c['Damage']]
        items['52003'] = items.get('52003', 0) + st.mean(x[0] for x in dr)
        return dict(items=items, cards=st.mean(x[1] for x in dr), kills=st.mean(c['Kills']))
    bands = []
    for a, b in BANDS:
        A, B = state(a), state(b); ca, cb = current(a), current(b)
        bands.append(dict(band=f'{a}-{b}', rate=(value(B['items']) - value(A['items'])) / (b - a) / 500,
                          cur_rate=(value(cb['items']) - value(ca['items'])) / (b - a) / 500,
                          cum_signets=B['items'].get('52003', 0), cum_cards=B['cards'], cum_coins=B['items'].get('1202', 0),
                          cum_market_cards=market(B['items'].get('1202', 0))['card_first_cards'], kills=B['kills'],
                          cur_cum_signets=cb['signets'], cur_cum_cards=cb['cards'], top=top_items(A['items'], B['items'], b - a)))
    out['bands'][fx] = bands
json.dump(out, open('light.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for fx, *_ in VAR:
    print('==', fx)
    for r in out['paths'][fx]:
        print(f"{r['name']:<10} val ${r['value_usd']:.0f} roi {r['roi'] and round(r['roi'], 2)} cur {r['cur_roi'] and round(r['cur_roi'], 2)} vs {r['vs_cur'] * 100:+.1f}% "
              f"sig {r['signets']:.1f} card {r['game_cards']:.2f} coins {r['coins']:.0f} mcard {r['market_cards']}")
    for b in out['bands'][fx]:
        print(' ', b['band'], round(b['rate'], 2), round(b['cur_rate'], 2), 'sig', round(b['cum_signets'], 1), 'card', round(b['cum_cards'], 2), 'mcard', b['cum_market_cards'],
              'cur sig', round(b['cur_cum_signets'], 1), 'cur card', b['cur_cum_cards'])
