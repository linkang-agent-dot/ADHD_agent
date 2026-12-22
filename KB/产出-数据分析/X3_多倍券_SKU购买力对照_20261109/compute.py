"""One ground truth for configuration, sales and item-level purchasing power."""
from collections import defaultdict
from pathlib import Path
import json
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT=Path(__file__).resolve().parent
CASE=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\第3包_20261030\扩白名单与定向跳转_20261109')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
proposal=read(CASE/'sku_proposal.json')
snapshot=read(CASE/'master_config_snapshot.json')
def records(k):
    t=snapshot['tables'][k]
    return [dict(zip(t[5],r)) for r in t[6:] if r and r[0].isdigit()]
packs={r['ID']:r for r in records('Pack__Pack')}
items={r['ID']:r for r in records('Item__Item')}
prices={r['Id']:int(r['Dollar'])/100 for r in records('Pack__PackPrice')}
shelf={r['PackID']:r for r in records('Pack__WeekSpecial') if r['Group'] in ['1','2','3']}
rewards=defaultdict(list)
for r in records('Reward__Reward'):rewards[r['RewardID']].append(r)
selected=[x for v in proposal['recommended_first_wave'].values() for x in v]
family_names={packs[i]['Name'] for i in selected if packs[i]['PackType']=='28'}
catalog_ids=[i for i,p in packs.items() if p['IsOn']=='1' and
             ((p['PackType']=='28' and p['Name'] in family_names) or i in selected or i=='4903008')]
metrics={(x['window'],str(x['iap_id'])):x for x in read(ROOT/'sku_metrics.json')['data']}
overview={x['window']:x for x in read(ROOT/'overview.json')['data']}
sales_prices=defaultdict(list)
for x in read(ROOT/'prices.json')['data']:sales_prices[str(x['iap_id'])].append(x)

def sales(i,w):
    s=metrics.get((w,i),dict(orders=0,buyers=0,gmv=0,repeat_buyers=0,max_user_orders=0,max_user_gmv=0,average_buying_days=0)).copy()
    n=overview[w]['payers']
    s.update(payer_rate=s['buyers']/n,arpu=s['gmv']/n,
             arppu=s['gmv']/s['buyers'] if s['buyers'] else None,
             repurchase_rate=s['repeat_buyers']/s['buyers'] if s['buyers'] else None)
    return s

def catalog_row(i):
    p=packs[i]; tier=shelf.get(i); eligible=[]; unchanged=[]
    for r in rewards[p['Content']]:
        assert r['ItemType']=='1' and r['DropType']=='1' and r['DropPara']=='10000'
        assert not r['MaxNum'] or r['MaxNum']==r['MinNum']
        it=items[r['ItemID']]
        x=dict(id=it['ID'],name=it['Name'],base=int(r['MinNum']),use_effect=it['UseEffect'],use_parameter=it['UseParameter'])
        if it['ID'] in ['1002','2022','70105'] or it['UseType']=='1':unchanged.append(x)
        else:eligible.append(x)
    price=prices[p['Price']]
    family=p['Name']; group=int(tier['Group']) if tier else None
    tab={1:'每日',2:'每周',3:'每月'}.get(group,'')
    location='商城 → 酒馆特供 → '+tab if tier else {
        '速效治疗药水':'速效治疗药水 → 获取途径购买窗',
        '异国美酒':'异国美酒 → 获取途径购买窗',
        '地牢药水包':'海妖地牢 → 潮汐药水获取途径购买窗'}[family]
    components={x['id']:{'name':x['name'],'quantity':x['base'],'unit':'个'} for x in eligible}
    if family=='通用加速礼包':
        minutes={'11001':1,'11002':5,'11004':60}
        components={'speed_hours':dict(name='通用加速',quantity=sum(x['base']*minutes[x['id']] for x in eligible)/60,unit='小时')}
    if family=='地牢药水包':
        assert all(x['use_effect']=='39' for x in eligible)
        components={'dungeon_stamina':dict(name='可恢复地牢体力',quantity=sum(x['base']*int(x['use_parameter']) for x in eligible),unit='点')}
    primary=next(iter(components))
    if family=='冒险阅历礼包':primary='1008'
    for c in components.values():
        c.update(base_per_usd=c['quantity']/price,coupon_quantity=c['quantity']*2,coupon_per_usd=c['quantity']*2/price)
    return dict(id=i,family=family,price=price,selected=i in selected,group=group,tab=tab,location=location,
                level=int(p['PlayerLv'] or 0),buy_count=int(p['BuyCount'] or 0),cycle=p['TimeCycleID'],
                chain_next=tier['ChainNext'] if tier else '',reward_id=p['Content'],bonus_items=eligible,
                unchanged_items=unchanged,components=components,primary=primary,
                sales30=sales(i,'30d'),sales7=sales(i,'7d'),sale_price_variants=sales_prices[i])

catalog=[catalog_row(i) for i in catalog_ids]
byid={x['id']:x for x in catalog}
for c in catalog:
    higher=[x for x in catalog if x['family']==c['family'] and x['price']>c['price'] and c['primary'] in x['components']]
    higher.sort(key=lambda x:(x['price'],x['group'] or 0,x['id']))
    c['higher_ids']=[x['id'] for x in higher]
    best=max(higher,key=lambda x:x['components'][c['primary']]['base_per_usd']) if higher else None
    c['best_higher_id']=best['id'] if best else None
    same=[x for x in higher if x['group']==c['group']]
    c['same_tab_next_id']=same[0]['id'] if same else None
    c['vs_higher']={}
    for x in higher:
        c['vs_higher'][x['id']]={key:c['components'][key]['coupon_per_usd']/other['base_per_usd']-1
                for key,other in x['components'].items() if key in c['components']}
    c['coupon_self_gain']=1.0

daily=read(ROOT/'daily.json')['data']
assert len(daily)==30 and daily[0]['partition_date']=='2026-10-10' and daily[-1]['partition_date']=='2026-11-08'
assert all(x['orders']>0 and x['orders']==x['distinct_orders'] for x in daily)
assert sum(x['orders'] for x in daily)==overview['30d']['orders']
assert round(sum(byid[i]['sales30']['gmv'] for i in selected),2)==overview['30d']['selected_gmv']
assert sum(byid[i]['sales30']['orders'] for i in selected)==overview['30d']['selected_orders']
price_mismatches=[c['id'] for c in catalog if any(abs(x['price']-c['price'])>.001 for x in c['sale_price_variants'])]
catalog_audit=read(ROOT/'catalog_audit.json') if (ROOT/'catalog_audit.json').exists() else None
if catalog_audit:
    assert catalog_audit['row_count']==len(catalog)*2
    for a in catalog_audit['data']:
        s=byid[str(a['iap_id'])]['sales30' if a['window']=='30d' else 'sales7']
        assert (a['orders'],a['buyers'],float(a['gmv']))==(s['orders'],s['buyers'],float(s['gmv']))

sources=ROOT/'sources';sources.mkdir(exist_ok=True)
paths=[
'client/Assets/Scripts/UI/Common/UIItemObtain.GiftPack.cs',
'client/Assets/Scripts/UI/Tools/UIHelper.ItemObtain.cs',
'client/Assets/Scripts/UI/Recharge/UIWeekSpecialPack.cs',
'server/GameServer.Hotfix/PlayerMeta/Storage/StorageMeta.Item.cs',
]
for path in paths:
    result=subprocess.run(['git','-C',r'C:\x3-project','show',snapshot['commit']+':'+path],capture_output=True,check=True)
    (sources/path.rsplit('/',1)[-1]).write_bytes(result.stdout)
obtain_ids=['735','875','100525']
save(sources/'configuration.json',dict(commit=snapshot['commit'],ref=snapshot['ref'],
    packs=[packs[i] for i in catalog_ids],rewards=[r for i in catalog_ids for r in rewards[packs[i]['Content']]],
    items=[items[i] for i in sorted({r['ItemID'] for i in catalog_ids for r in rewards[packs[i]['Content']]})],
    prices=records('Pack__PackPrice'),shelf=[r for i,r in shelf.items() if i in catalog_ids],
    obtains=[{k:v for k,v in r.items() if k and v} for r in records('ItemObtain__ItemObtain') if r['ID'] in obtain_ids]))

gt=dict(title='多倍券候选SKU：经营现状与美元购买力对照',
    status='只读建议，尚未改业务配置或代码；用券数量是方案测算',
    audience='让策划判断哪些SKU值得开放多倍券，以及低价用券是否压过高档原价。',
    window30='2026-10-10—2026-11-08',window7='2026-11-02—2026-11-08',timezone='UTC+8',
    server_scope='数仓X3全部有有效现金支付记录的服务器；不人为筛服',
    config_ref=snapshot['ref'],config_commit=snapshot['commit'],
    history_source=str(CASE/'sku_proposal.json'),overview=overview,selected_ids=selected,catalog=catalog,
    price_mismatches=price_mismatches,
    audit=dict(days=30,duplicate_orders=0,positive_control_orders=byid['19220']['sales30']['orders'],
    selected_gmv_reconciled=True,selected_orders_reconciled=True,catalog_count=len(catalog),explicit_catalog_left_join=bool(catalog_audit)),
    caveats=[
    '销量不是多倍券上线效果；本报告没有推断增量收入。',
    '高价对照为同一家族、价格更高的开启配置。首页取核心道具单位产出最高者，允许跨日/周/月；逐SKU展开保留全部高价档及相同页签的下一档。',
    '跨页签只比较单位产出，不代表玩家可立即买到；链档、前置购买、等级、周期与活动仍按原规则。',
    '英雄美酒7001与异国美酒7002是不同道具，互不折算。钻石、VIP、额外积分保持原数量。',
    '组合包按各道具分别比较；主表只取核心道具，不代表整包ROI翻倍。地牢体力、加速时长仅作同用途归一。',
    '界面归属核自配置与代码，未在本轮占用共享Unity实机复现；具体玩家当前可见性未验证。',
    '当前master配置用于现在用券方案；30天销售按订单SKU归属，不把当前数量当成过去每笔订单实际发货量。',
    ])
save(ROOT/'ground_truth.json',gt)
print(json.dumps(dict(catalog=len(catalog),overview=overview,price_mismatches=price_mismatches),ensure_ascii=False))
for i in selected:
    c=byid[i];b=c['best_higher_id'];print(i,c['family'],c['sales30']['orders'],b,
       round(c['vs_higher'][b][c['primary']]*100,2) if b else None)
