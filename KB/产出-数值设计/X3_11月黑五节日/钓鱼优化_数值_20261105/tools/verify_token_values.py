"""统一代币价值：独立对照真实价格与官方价值，校验前置章节和下游绑定。"""
from pathlib import Path
import json,hashlib,math
from bs4 import BeautifulSoup
from token_value_basis import fish_coin_valuation,coin_reference_usd,bait_recovery_usd,coin_recovery_usd
from token_values_report import md_section
from target_rewards import reward_record

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/代币价值_1748'
d=json.loads((OUT/'代币价值.json').read_text(encoding='utf-8'));checks=[]
near=lambda a,b:math.isclose(a,b,abs_tol=1e-10)
def check(name,ok):checks.append({'name':name,'passed':bool(ok)})
official=json.loads((ROOT/'sources/per_bait/官方完整道具价值摘录.json').read_text(encoding='utf-8'))
shop=json.loads((ROOT/'evidence/per_bait_value.json').read_text(encoding='utf-8'))['fish_shop']
anchor=next(x for x in shop if x['id']==850110)
reference=official['11004']['gems']/500/anchor['x3_price']
check('reference independent official/store division',near(reference,0.02666666666666667) and near(d['default_coin_valuation']['pro_rata_usd_per_coin'],reference) and d['default_coin_valuation']==fish_coin_valuation())
check('recovery and generic units official',near(d['unused_bait_recovery_usd'],200/500) and near(d['coin_recovery_usd'],official['1008']['gems']/500) and near(bait_recovery_usd(),.4) and near(coin_recovery_usd(),.00006))
check('all source fingerprints fresh',all(hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==sha for f,sha in d['sources'].items()))
exp=json.loads((ROOT/'收口_20261109/免费付费体验_1722/免费付费模型.json').read_text(encoding='utf-8'))
check('historical and current numerical reference unchanged',exp['valuation']==fish_coin_valuation() and reward_record()['valuation']==exp['valuation'])
for key in ['general','optimal']:
    z=d['coin_acquisition'][key];x=exp['cases'][key];free=exp['cases']['free']['coin']
    check(key+' whole-path actual dollars per coin',near(z['cash_usd'],x['cash_cents']/100) and near(z['gross_cash_per_coin'],x['cash_cents']/100/x['coin']))
    check(key+' incremental dollars remove same free baseline',near(z['free_baseline_coin'],free) and near(z['incremental_cash_per_coin'],x['cash_cents']/100/(x['coin']-free)))
cat=json.loads((ROOT/'收口_20261109/兑换美元成本/兑换美元成本_模型.json').read_text(encoding='utf-8'))['catalog']
for row in d['bait_bundles']:
    source=next(x for x in cat if x['sku']==row['sku'])
    assert row['cents']==source['cents'] and row['bait']==source['bait'] and near(row['gross_cash_per_bait'],source['cents']/100/source['bait'])
check('20 bait bundle prices and quantities exact',len(d['bait_bundles'])==len(cat)==20)
for row in d['assist_bundles']:
    source=next(x for x in cat if x['sku']==row['sku'])
    assert row['assist']==source['assist'] and near(row['gross_cash_per_assist'],source['cents']/100/source['assist'])
check('6 assist bundle ratios, not independent item prices',len(d['assist_bundles'])==6)
known=[];missing=[]
for row in d['shop_value_rows']:
    source=next(x for x in shop if x['id']==row['row'])
    assert row['coins']==source['x3_price'] and row['quantity']==source['x3_quantity'] and row['limit']==source['x3_limit']
    if source['known_unit_gems'] is None:
        assert row['known_goods_usd'] is None and row['usd_per_coin_from_goods'] is None;missing.append(row)
    else:
        usd=source['known_unit_gems']/500*source['x3_quantity']
        assert near(row['known_goods_usd'],usd) and near(row['usd_per_coin_from_goods'],usd/source['x3_price']);known.append(row['usd_per_coin_from_goods'])
check('20 shop rows price quantity cap; 15 independently priced',len(d['shop_value_rows'])==20 and len(known)==15 and len(missing)==5)
check('actual shop coin-value range',near(min(known),.025) and near(max(known),.066665))
unknown={x['name']:x['reference_usd'] for x in d['tokens']}
check('unpriced card interaction assist XP and rights not invented',all(unknown[k] is None for k in ['定向辅助','纪念卡','皮肤互动道具','BP经验','累计钓鱼积分','英雄皮肤本体','鱼竿权益道具']))
check('all 10 dedicated token/progress groups included',len(d['tokens'])==10)
for row in d['unpriced_item_cost_proxies']:
    assert row['intrinsic_asset_usd'] is None and near(row['reference_cost_equivalent_usd'],row['coins']*reference)
    for key in ['general','optimal']:
        source=next(x for x in exp['cases'][key]['cash_to_coin_goals'] if x['coin_goal']==row['coins'])
        assert row['actual_route_milestones'][key]==source
check('card/interaction cost proxies distinct from unknown asset prices',len(d['unpriced_item_cost_proxies'])==3)
check('40 normal EV dollar values use one reference',len(d['normal_fish'])==40 and all(near(z['reference_usd_per_fish'],z['coin_per_fish']*reference) and near(z['reference_usd_per_action'],z['coin_per_action']*reference) for z in d['normal_fish']))
check('4 whole-path fish means use same reference',len(d['path_fish'])==4 and all(near(z['reference_usd_per_fish'],z['coin_per_fish']*reference) for z in d['path_fish']))
check('ordinary materials generic anchors official',all(near(z['usd_per_item'],official[z['item']]['gems']/500) for z in d['generic_pack_anchors']))
md=(ROOT/'正式值_给98_20261109.md').read_text(encoding='utf-8')
check('value chapter first, exact same source',md.index('## 0. 代币价值')<md.index('## 1.')<md.index('## 2.') and md_section().strip() in md)
s=BeautifulSoup((ROOT/'正式值_给98_20261109.html').read_text(encoding='utf-8'),'html.parser')
check('first tab is values and exact model embedded',s.select('[role=tab]')[0]['id']=='tab-values' and json.loads(s.select_one('#fishing-token-values-data').get_text())==d)
text=s.select_one('#panel-values').get_text(' ',strip=True)
check('all core dollar values visible',all(x in text for x in ['$0.026667','$0.015788','$0.031654','$0.588118','$0.999500','$74.6667','未核独立价','2000XP']))
check('costs, purposes, gross bundles and cash milestones distinguished',all(x in text for x in ['综合平均取得成本','增量取得成本','不是该门槛最低价攻略','不是独立售价','不是现金','后文统一从这里取数']))
check('downstream chapters explicitly cite value chapter',all('第0节「代币价值」' in s.select_one(selector).get_text() for selector in ['#panel-experience','#panel-targets']))
check('same 4-route experience model untouched',json.loads(s.select_one('#fishing-experience-data').get_text())==exp)
result={'checks':checks,'passed':all(x['passed'] for x in checks),'html_sha256':hashlib.sha256((ROOT/'正式值_给98_20261109.html').read_bytes()).hexdigest()}
(OUT/'核对结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'passed':result['passed'],'checks':len(checks),'failed':[x for x in checks if not x['passed']]},ensure_ascii=False))
raise SystemExit(0 if result['passed'] else 1)
