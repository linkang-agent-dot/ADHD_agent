# 弹珠(弹珠币1215/高级券1218) vs 万圣开箱(勋章1235)：同为活动相关付费 $100–300 的玩家，每美元拿到多少币，再逐个商品折成「要花多少美元」
import json, statistics as st, os
H = os.path.dirname(os.path.abspath(__file__))
pa = json.load(open(os.path.join(H, '..', 'player_analysis.json'), encoding='utf-8'))
mar = [p for p in pa['players'] if 100 <= p['direct_usd'] + p['bp_usd'] <= 300]
assets = {r['user_id']: r for r in json.load(open(os.path.join(H, 'box_assets_corrected.json'), encoding='utf-8'))['rows']}
orders = json.load(open(os.path.join(H, 'box_orders.json'), encoding='utf-8'))['rows']
box = [(o, assets[o['user_id']]) for o in orders if 100 <= o['box_with_keys_usd'] <= 300 and o['user_id'] in assets]

def rate(xs):  # 合计币 ÷ 合计美元（含免费产出，口径=这个付费档玩家整体每美元拿到多少）
    return sum(c for c, u in xs) / sum(u for c, u in xs)

m_usd = [(p['direct_usd'] + p['bp_usd']) for p in mar]
coin = rate([(p['coin_received'], p['direct_usd'] + p['bp_usd']) for p in mar])
adv = rate([(p['advanced_received'], p['direct_usd'] + p['bp_usd']) for p in mar])
med = rate([(a['medals_in'], o['box_with_keys_usd']) for o, a in box])
out = {'marble_players': len(mar), 'box_players': len(box), 'coin_per_usd': coin, 'adv_per_usd': adv, 'medal_per_usd': med,
       'marble_median_usd': st.median(m_usd), 'box_median_usd': st.median([o['box_with_keys_usd'] for o, a in box]),
       'adv_max_received': max(p['advanced_received'] for p in pa['players'])}
# 同一商品两边售价（配置：Shop 1721/1722 万圣弹弹乐，ActvExchange 1352 万圣珍宝集市）
items = [  # 名称, 勋章价, 弹珠价, 弹珠币种
    ('万能传奇信物', 200, 1700, 'coin'), ('传奇英雄装备宝箱', 700, 12000, 'coin'), ('通用技能碎片', 200, 3400, 'coin'),
    ('传奇技能书', 20, 350, 'coin'), ('神秘金属', 25, 200, 'coin'), ('高级木板', 8, 100, 'coin'),
    ('万能互动信物', 10000, 16000, 'adv'),
]
rows = []
for n, mp, bp, cur in items:
    usd_box = mp / med
    usd_mar = bp / (coin if cur == 'coin' else adv)
    rows.append({'item': n, 'medal_price': mp, 'marble_price': bp, 'currency': cur,
                 'usd_box': round(usd_box, 3), 'usd_marble': round(usd_mar, 3), 'ratio': round(usd_mar / usd_box, 2),
                 'marble_price_to_match_box': round(usd_box * (coin if cur == 'coin' else adv))})
out['items'] = rows
json.dump(out, open(os.path.join(H, 'price_compare.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in out.items() if k != 'items'}, ensure_ascii=False))
for r in rows: print(r)
