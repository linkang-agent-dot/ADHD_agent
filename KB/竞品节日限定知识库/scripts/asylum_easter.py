"""Check Easter finite rewards, seven package prices, paid emoji and Halloween dice offers."""
import csv
import json
from datetime import datetime
from decimal import Decimal
from pathlib import Path

BASE=Path('D:/gamelab_cache/last_asylum/probe_20261116')
OUT=Path(__file__).resolve().parent.parent/'LastAsylum'
def rows(name):
    with (BASE/'tables'/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def table(name,key='id'):return {r[key]:r for r in rows(name)}
items=table('item');base=table('activitybase');display=table('activitydisplay')
assert base['820010301']['shopID']=='9035'
assert not {'9035','9036'} & set(table('shopbase')) and rows('shoppage')==[]
act=table('luckydrawact')['820010101'];pool=rows('luckydrawreward');gifts=table('giftbase')
products=table('product','productID');days=sorted(rows('giftluckydrawbase'),key=lambda r:int(r['day']))
assert base['820010101']['openingBaseLv']=='6' and base['820010101']['type']=='201'
assert len(pool)==7 and {r['actId'] for r in pool}=={'820010101'}
assert [int(r['weight']) for r in pool]==[5000,2500,1250,650,310,150,80]
assert '不会重复获得' in display['8200101']['activityInstruction']
assert [r['day'] for r in days]==list(map(str,range(1,8)))
offers=[]
for day in days:
    gift=gifts[day['id']];product=products[gift['actualPriceID']]
    assert gift['purchaseLimit']=='1' and product['currency']==product['currencyCode']=='USD'
    assert product['price']=='4.99'
    assert any(z.get('id')=='easter_golden_ticket' and z['count']==50 for z in json.loads(gift['item']).values())
    offers.append({'day':day['day'],'gift':gift,'product':product})
bp=table('battlepass')['8200102'];rewards=[r for r in rows('battlepassreward') if r['rewardGroupID']=='8200102']
first=next(r for r in rewards if r['lv']=='1');assert first['point']=='100'
assert any(z.get('id')=='item_MapEmoji_dianzan' for z in json.loads(first['chargeReward1']).values())
assert '永久' in items['item_MapEmoji_dianzan']['name']
assert [products[gifts[bp[f]]['actualPriceID']]['price'] for f in ['gift1','gift2']]==['4.99','19.99']
sums={f:sum(z['count'] for r in rewards for z in json.loads(r[f]).values() if z.get('id')=='easter_golden_ticket')
    for f in ['freeReward','chargeReward1','chargeReward2']}
assert sums=={'freeReward':60,'chargeReward1':90,'chargeReward2':240}
manifest=json.loads((BASE/'code/tar_member_manifest.json').read_text(encoding='utf-8'))
def source(suffix):
    matches=[r for r in manifest['sources'] if r['member'].endswith(suffix)];assert len(matches)==1
    return Path(matches[0]['file']).read_text(encoding='utf-8')
ui=source('/luckydrawmainsub.lua');egg=source('/luckydraweggitem.lua')
assert 'self.actData.drawRewardMap' in ui and 'table.containsvalue(self.actData.drawRewardMap, v)' in ui
assert 'self.actData.drawNum <= 0' in ui and 'math.random(1, i - 1)' in ui
assert 'LuckyDrawRewardC2S' in egg and 'posId = self.pos' in egg
assert 'RechargeFunction.GetItemPrice(giftCfg.actualPriceID)' in ui
halloween=[]
for gift in gifts.values():
    if gift['giftGroup']!='998004001':continue
    product=products.get(gift['actualPriceID'])
    coin=sum(z['count'] for z in json.loads(gift['item']).values() if z.get('id')=='halloween_raffle_ticket')
    halloween.append({'gift':gift,'product':product,'halloween_dice':coin})
assert len(halloween)==8
assert gifts['998004001']['actualPriceID']==''
proof={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS',
    'version':'1.0.108 /108 + first-start cache; scripts from same gamelab export archive',
    'activity':act,'rule':display['8200101']['activityInstruction'],'pool':pool,
    'raw_weight_sum':sum(int(r['weight']) for r in pool),'seven_day_offers':offers,
    'seven_list_prices_usd_sum':str(sum(Decimal(o['product']['price']) for o in offers)),
    'battlepass':{'template':bp,'first_level':first,'permanent_emoji':items['item_MapEmoji_dianzan'],
        'gift1':gifts[bp['gift1']],'gift2':gifts[bp['gift2']],'coin_totals_by_column':sums},
    'halloween_dice_offers':halloween,'code_sources':manifest,
    'limits':['raw weights are not proven live probabilities; drawRewardMap state and result come from server',
        'client math.random shuffles displayed eggs; not reward generation evidence',
        'hammer increase is described by rules/UI, absent from gift item payload; no server increment verified',
        'seven price sum is arithmetic for seven SKUs, not a guaranteed real order or skin acquisition cost',
        'paid columns kept separate; higher tier includes lower tier not verified',
        'Easter shop9035 and Halloween shop9036 actual goods, skin placement, live prices and schedule still missing']}
(OUT/'easter_evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':'PASS','seven_sku_prices_usd_sum':proof['seven_list_prices_usd_sum'],
    'pool_rows':7,'raw_weight_sum':proof['raw_weight_sum'],'bp_coin_columns':sums,
    'halloween_dice_offers':len(halloween)},ensure_ascii=False))
