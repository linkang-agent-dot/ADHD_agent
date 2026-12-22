"""Check Dragon Boat sign reward, exchange goods and equal text bonuses across skins."""
import csv
import json
from datetime import datetime
from pathlib import Path

BASE=Path('D:/gamelab_cache/Wild_Water_World/probe_20261116/tables')
OUT=Path(__file__).resolve().parent.parent/'WildWaterWorld'
def rows(name):
    with (BASE/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
items={r['id']:r for r in rows('ItemCfg')};sign=rows('DuanwuDailySignCfg')
assert [r['signDay'] for r in sign]==list(map(str,range(1,8)))
assert ['端午活动头像框',1] in json.loads(sign[1]['rewards'])
assert json.loads(items['端午活动头像框']['descParams'])==['龙舟争渡','技能强度','1%','永久']
sums={k:sum(n for r in sign for key,n in json.loads(r['rewards']) if key==k)
    for k in ['活动26端午_粽叶','活动26端午_龙舟令']}
assert sums=={'活动26端午_粽叶':35,'活动26端午_龙舟令':14}
shops={r['itemId']:r for r in rows('DuanwuFestivalShopCfg')}
fleet=[]
for row,item,price in [('1','远征船皮肤7',8600),('2','远征船皮肤4',22600),
    ('3','远征船皮肤6',4600),('4','远征船皮肤5',4600)]:
    assert json.loads(shops[row]['item'])==[item,1]
    assert json.loads(shops[row]['price'])==['活动26端午_货币',price]
    assert items[item]['type']=='舰队皮肤'
    fleet.append({'shop':shops[row],'item':items[item]})
for key in ['远征船皮肤5','远征船皮肤7']:
    assert '世界中行军速度+10%' in items[key]['desc'] and '技能强度+2%' in items[key]['desc']
assert '200~600金币' in items['远征船皮肤4']['desc'] and '技能强度+5%' in items['远征船皮肤4']['desc']
assert '维修时间-15%' in items['远征船皮肤6']['desc'] and '对手耐久消耗+20' in items['远征船皮肤6']['desc']
spring=next(r for r in rows('SpringAtkRewardCfg') if r['id']=='37')
assert spring['atkTarget']=='780000' and ['远征船皮肤4',1] in json.loads(spring['rewards'])
combos=rows('DuanwuZongziComboCfg');assert len(combos)==16
assert {r['reward'] for r in combos}=={'["活动26端午_货币", 30]'}
daily=next(r for r in rows('DuanwuDailyDealCfg') if r['packId']=='1000')
assert daily['price']=='0' and ['活动26端午_粽叶',2] in json.loads(daily['rewards'])
free=next(r for r in rows('DuanwuSelectPackCfg') if r['packId']=='1000')
assert free['price']=='0' and ['活动26端午_粽子',1] in json.loads(free['fixedRewards'])
code_base=BASE.parent/'code'
view=(code_base/'DuanWuView.ts').read_text(encoding='utf-8')
shop=(code_base/'DuanWuShopPop.ts').read_text(encoding='utf-8')
shop_item=(code_base/'DuanWuExchangeShopItem.ts').read_text(encoding='utf-8')
util=(code_base/'DuanWuUtil.ts').read_text(encoding='utf-8')
game=(code_base/'ZongziGameView.ts').read_text(encoding='utf-8')
assert 'ExchangeShopDetailRequest' in view and 'DUAN_WU_SHOP_POP,t.product,t.couponUsed' in view
assert 'this._shopData=this._args[0]' in shop
assert 'this._itemNum=t.limitBuyTimes-t.buyTimes' in shop_item
assert 'this._factorList=[1,10,50]' in game and 'this._itemCount=16' in game
assert 'PeelZongziRevealRequest' in game and 'position:e+1' in game
assert 's.bonusReward&&this._playBonusRewardAni(s.bonusReward)' in game
assert game.count('this._cfgs')==2
assert 'couponUsed.findIndex((t=>t==o.tier));t>=o.tier&&-1==r&&(e=o)' in util
cart=rows('DuanwuShoppingCartCfg')
assert [(int(r['tier']),int(r['discount'])) for r in cart]==[(1500,150),(2000,400),(2500,750),(3000,1200),(4000,2000),(5000,2500),(7500,3750),(10000,5000),(15000,7500),(20000,10000)]
runtime={'server_shop_input':'ExchangeShopDetailRequest -> product/couponUsed -> ShopPop -> limitBuyTimes-buyTimes',
         'peel_grid_cells':16,'factor_options':[1,10,50],
         'server_reveal':'PeelZongziRevealRequest(position1..16) -> result/reward/bonusReward',
         'combo_table_use_in_exported_view':'initialized/assigned only; no local table reward computation',
         'cart_discounts':cart,'coupon_selection':'last eligible unused tier in current config iteration order',
         'code_files':[str(code_base/n) for n in ['DuanWuView.ts','DuanWuShopPop.ts','DuanWuExchangeShopItem.ts','DuanWuUtil.ts','ZongziGameView.ts']]}
proof={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS',
    'version':'com.iyagames.flotshelter /1.3.4/456',
    'sign':sign,'sign_item':items['端午活动头像框'],'sign_list_totals':sums,
    'fleet_offers':fleet,'spring_same_item':spring,'combos':combos,'daily_free':daily,'select_free':free,
    'active_progress':rows('DuanwuActiveRewardCfg'),'recharge':rows('DuanwuRechargeCfg'),
    'shopping_cart_raw':cart,'runtime_static':runtime,
    'limits':['fleet identity/bonuses are item descriptions; no complete fleet entity or runtime effect audit',
        'fleet duration not explicitly established, unlike sign frame permanent text',
        'same text bonuses for boat5/7 do not prove every hidden/system effect identical',
        'combo reward30 does not prove each craft grants30; actual reveal and bonus amounts come from server',
        'shop limits and coupon-used state are server supplied; actual values, reset scope and settlement not captured',
        'no total free currency, days-to-skin, daily reset or live availability claim',
        'cash pack price fields not mapped to actual overseas SDK; no RMB/USD inference']}
(OUT/'duanwu_evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':'PASS','sign_days':7,'permanent_frame_day':2,'fleet_exchange_prices':[8600,22600,4600,4600],
    'combo_rows':16,'sign_material_totals':sums},ensure_ascii=False))
