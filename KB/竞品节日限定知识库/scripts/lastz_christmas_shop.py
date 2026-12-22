"""Join the three configured Christmas shop groups without merging their currencies."""
import csv
import json
import re
from datetime import datetime
from pathlib import Path

BASE=Path('D:/gamelab_cache/lastz/probe_20261116')
OUT=Path(__file__).resolve().parent.parent/'LastZ'
def rows(name):
    with (BASE/'tables'/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def table(name):return {r['id']:r for r in rows(name)}
lang=json.loads((BASE/'lang/zh_CN.json').read_text(encoding='utf-8'))
goods=table('goods'); panel=table('activity_panel'); skin=table('aps_new_heros_skin')
deco=table('decoration'); shop=rows('aps_shop')
selected=[r for r in shop if r['activity_id'] in {'498009','498109'}]
assert len(selected)==57
groups=[]
for server,activity,hero,first in [('281-575','498009','222301',400211),
                                    ('33-280','498009','222319',400231),
                                    ('1-32','498109','222319',400251)]:
    group=[r for r in selected if r['server']==server and r['activity_id']==activity]
    assert len(group)==19 and all(r['currency']=='2;241638' for r in group)
    indexed={r['id']:r for r in group}
    for offset,item,cost,limit in [(0,'241141',60000,1),(1,'244041',5000,1),
                                 (2,hero,5000,1),(3,'243123',2400,1),(7,'243123',3000,80)]:
        r=indexed[str(first+offset)]
        assert (r['goods'],r['goods_num'],r['currency_num'],r['cycle_times'])==(item,'1',str(cost),str(limit))
        assert r['cycle']=='7'
    assert panel[activity]['para1']=='241638' and panel[activity]['needMainCityLevel']=='10'
    assert lang[panel[activity]['name']]=='圣诞商店'
    groups.append({'server_field':server,'activity_id':activity,'rows':group,
                   'hero_outfit_item':hero,'panel':panel[activity]})
assert lang[goods['241638']['name']]=='圣诞礼券'
assert '圣诞礼品店' in lang[goods['241638']['description']]
assert '永久' in lang[goods['241141']['name']]
assert goods['241141']['para1']=='10021' and deco['10021']['para_gain']=='241141;0'
assert deco['10021']['type']=='1'
assert goods['244041']['para1']=='20036' and deco['20036']['para_gain']=='244041;0'
assert '头像框' in lang[goods['244041']['description']]
assert goods['222301']['para1']=='2705' and skin['2705']['unlock_para']=='222301'
assert goods['222319']['para1']=='2902' and skin['2902']['unlock_para']=='222319'
assert skin['2902']['hero_id']=='5000' and '瑟琳娜' in lang[goods['222319']['description']]
assert lang[skin['2705']['skin_name']]=='劳拉的圣诞节'
assert lang[skin['2902']['skin_name']]=='圣诞熊'
general=table('aps_new_heros_skin_shop')['1001001']
assert general['goods']=='222301' and general['price_type_para']=='600;420'
assert lang[goods['222303']['name']]=='礼品券' and '241638'!='222303'
template=(BASE/'lua/CommonShopGoodsTemplate.lua').read_text(encoding='utf-8')
manager=(BASE/'lua/CommonShopManager.lua').read_text(encoding='utf-8')
assert 'self.currencyId = currencyArr[2]' in template and 'self.costNum = message.currency_num' in template
assert 'self.maxTimes = message.cycle_times' in template
assert 'for i, v in ipairs(msg.shopInfo)' in manager and 'newOne:ParseData(v)' in manager
helpers={'241633','241634','241635','241636'}
hits=[]
for path in sorted((BASE/'tables').glob('*.csv')):
    for r in rows(path.stem):
        fields={k:v for k,v in r.items() if set(re.findall(r'\d+',v or ''))&helpers}
        if fields:hits.append({'table':path.name,'row_id':r.get('id'),'fields':fields})
assert {h['table'] for h in hits}=={'goods.csv','activity_santa_animals.csv'}
items=['241141','244041','222301','222319','243123','241638','222303']
proof={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS',
       'version':'1.250.728 / hot datatable 2408','groups':groups,
       'items':{i:{k:goods[i][k] for k in ['id','name','description','type','para1']}|
                  {'name_text':lang.get(goods[i]['name']),'description_text':lang.get(goods[i]['description'])} for i in items},
       'entities':{'castle':deco['10021'],'frame':deco['20036'],'hero_skins':[skin['2705'],skin['2902']]},
       'other_currency_shop':general,'helper_candidates_in_downloaded_tables':hits,
       'reader_boundary':'CommonShop template parses server shopInfo messages; no proof current server sends these static rows',
       'limitations':['server ranges and cycle7 are raw config; no cycle reset semantics or current eligibility proof',
                      'Christmas vouchers 241638 and general tickets 222303 are different currencies; no cash exchange rate',
                      'only castle item explicitly permanent; no permanent claim for hero outfits/frame/tree',
                      'tree item identity retained but its para1 entity not joined to decoration',
                      'helper search covers downloaded 17 tables, not all project data; acquisition still unknown',
                      'no live stock, actual consumption/grant, active dates or free attainability verification']}
(OUT/'christmas_shop_evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'result':'PASS','shop_rows':len(selected),'server_groups':len(groups),'helper_acquisition_resolved':False},ensure_ascii=False))
