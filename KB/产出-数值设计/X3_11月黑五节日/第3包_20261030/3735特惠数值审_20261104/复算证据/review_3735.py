"""Read immutable git TSVs; audit fixed packs and daily purchase exposure."""
from pathlib import Path
import argparse, collections, csv, hashlib, io, json, statistics, subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
from x3_pack_rate_compare import UNIT

ap = argparse.ArgumentParser()
ap.add_argument('--repo', required=True)
ap.add_argument('--ref', required=True)
ap.add_argument('--out', required=True)
a = ap.parse_args()
out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
raw_dir = out / 'source_tsv'; raw_dir.mkdir(exist_ok=True)
sources = {}

def table(name):
    p = 'gdconfig/tsv/' + name + '.tsv'
    data = subprocess.check_output(['git', '-C', a.repo, 'show', a.ref + ':' + p])
    (raw_dir / (name + '.tsv')).write_bytes(data)
    sources[p] = hashlib.sha256(data).hexdigest()
    rows = list(csv.reader(io.StringIO(data.decode('utf-8-sig')), delimiter='\t'))
    return [{k: row[i] if i < len(row) else '' for i,k in enumerate(rows[5]) if k}
            for row in rows[6:] if row and row[0].isdigit()]

packs = {x['ID']:x for x in table('Pack__Pack')}
prices = {x['Id']:int(x['Dollar'])/100 for x in table('Pack__PackPrice')}
items = {x['ID']:x for x in table('Item__Item')}
rewards = collections.defaultdict(list)
for x in table('Reward__Reward'): rewards[x['RewardID']].append(x)
week = table('Pack__WeekSpecial')
cycles = {x['ID']:x for x in table('TimeCycle__TimeCycle')}
shop = {x['ID']:x for x in table('Shop__ShopItemCfg')}
ao = {x['ID']:x for x in table('ActvOnline__ActvOnline')}
chains = {x['ID']:x for x in table('Pack__ChainPack')}
units = dict(UNIT)
assert shop['1000029']['ItemID']=='1015' and shop['1000029']['ConsumeItem']=='1002'
units['1015'] = float(shop['1000029']['Price'])/float(shop['1000029']['BuyNum'])
for iid, sid in [('1001','1000035'),('5003','1000013')]:
    assert shop[sid]['ItemID']==iid and shop[sid]['ConsumeItem']=='1002' and shop[sid]['ShopType']=='1011'
    units[iid]=float(shop[sid]['Price'])/float(shop[sid]['BuyNum'])
assert units['1015']==0.03 and units['52003']==1000 and units['1142']==0.03
assert units['1008']==0.01 and units['55100']==50 and units['2022']==200
phase_names = ['海妖','英雄','船只']
clone_ids = ['2810063','2810039','2810064','2810003','2810004','2810005','2810027','2810059','2810060']

def pack_value(pid):
    p=packs[pid]; details=[]; total=0; unknown=[]
    for row in rewards[p['Content']]:
        iid=row['ItemID']; q=float(row['MinNum'] or 0)
        assert row['MaxNum']=='' and row['ItemType']=='1', row
        u=units.get(iid); v=None if u is None else u*q
        if v is None: unknown.append(iid)
        else: total+=v
        details.append({'reward_row':row['ID'],'item':iid,'name':items[iid]['Name'],
                        'quantity':q,'unit_gems':u,'value_gems':v})
    usd=prices.get(p['Price'],0)
    return {'pack':pid,'name':p['列1'],'price_usd':usd,'reward':p['Content'],
            'details':details,'priced_value_gems':total,'unknown_items':unknown,
            'roi':None if unknown or not usd or not details else total/(usd*500),
            'roi_without_vip':None if unknown or not usd else (total-sum(x['value_gems'] or 0 for x in details if x['item']=='2022'))/(usd*500),
            'tag':p['Tag'],'buy_count':int(p['BuyCount'] or 0),'guild_gift':p['GuildGift'],
            'all_fields':p}

special=[]
for i in range(9):
    pid=str(3735001+i); x=pack_value(pid); src=pack_value(clone_ids[i])
    sig=lambda x: sorted((d['item'],d['quantity']) for d in x['details'])
    assert sig(x)==sig(src) and x['price_usd']==src['price_usd'] and x['guild_gift']==src['guild_gift']
    assert not x['unknown_items'] and x['buy_count']==1
    x.update(phase=phase_names[i//3],source_pack=clone_ids[i],clone_exact=True,
             source_buy_count=src['buy_count'])
    special.append(x)

cohort=[]
for w in week:
    p=packs.get(w['PackID'])
    if p is None or p['IsOn']!='1' or p['PackType']!='28': continue
    tc=cycles.get(p['TimeCycleID'])
    if not tc or tc['IsOn']!='1': continue
    x=pack_value(p['ID'])
    if x['price_usd'] not in [19.99,49.99,99.99]:continue
    x.update(group=w['Group'],chain_next=w['ChainNext'],timecycle=p['TimeCycleID'])
    cohort.append(x)
stats=[]
for group,label in [('2','每周特惠'),('all','日周月特惠合并')]:
    for price in [19.99,49.99,99.99]:
        selected=[x for x in cohort if x['price_usd']==price and (group=='all' or x['group']==group)]
        eligible=[x for x in selected if x['roi'] is not None]
        # Unpriced packs may sit anywhere: bound the median without treating them as zero.
        known=sorted(x['roi'] for x in eligible)
        missing=len(selected)-len(eligible)
        lo=statistics.median(sorted([0]*missing+known)) if selected else None
        hi=statistics.median(sorted(known+[float('inf')]*missing)) if selected else None
        stats.append({'cohort':label,'price_usd':price,'configured_count':len(selected),
            'priced_count':len(eligible),'median_roi':statistics.median(x['roi'] for x in eligible) if eligible else None,
            'all_configured_median_bounds':[lo,hi],
            'median_without_vip':statistics.median(x['roi_without_vip'] for x in eligible) if eligible else None,
            'packs':[x['pack'] for x in eligible],
            'excluded':[{k:x[k] for k in ['pack','unknown_items']} for x in selected if x not in eligible]})

def total_pack_list(rows, times):
    totals=collections.defaultdict(float)
    for x in rows:
        for d in x['details']: totals[d['item']]+=d['quantity']*times
    return {'purchases':len(rows)*times,'spend_usd':round(sum(x['price_usd'] for x in rows)*times,2),
            'priced_value_gems':round(sum(x['priced_value_gems'] for x in rows)*times,2),
            'items':dict(totals)}

exposure=[]
for days in [1,2,3,5]:
    for phase in phase_names:
        xs=[x for x in special if x['phase']==phase]
        z=total_pack_list(xs,days);z.update(phase=phase,daily_quota_windows=days)
        z['source_one_week_items']=dict(collections.Counter({}))
        baseline=collections.defaultdict(float)
        for x in xs:
            for d in x['details']: baseline[d['item']]+=d['quantity']*x['source_buy_count']
        z['source_one_week_items']=dict(baseline);exposure.append(z)
    z=total_pack_list(special,days);z.update(phase='三期累计',daily_quota_windows=days);exposure.append(z)

for i in range(3):
    aid=str(106150+i);cid=str(950+i)
    assert ao[aid]['ChainPackID']==cid and ao[aid]['PackDailyRefresh']=='1'
    assert ao[aid]['TimeController']=='0' and chains[cid]['CustomParameters']=='5|0|0|0|2'

result={'source_ref':a.ref,'repo':a.repo,'usd_to_gems':500,'units_used':{i:units[i] for i in ['1142','52003','1008','1015','55100','1002','2022']},
        'source_sha256':sources,'special':special,'peer_packs':cohort,'peer_statistics':stats,
        'exposure':exposure,'ao_rows':[ao[str(106150+i)] for i in range(3)],
        'chain_rows':[chains[str(950+i)] for i in range(3)],'shop_hardwood_anchor':shop['1000029'],
        'valuation_limits':['2022 VIP历史沿用估值，另列无VIP敏感性','1142沿用策划钻石基准，非纯售卖锚','公会礼及周月积分奖未计入个人直给ROI，绝非按零价值处理','当前数据启用候选，不证明某具体玩家此刻可购买']}
(out/'audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('SPECIAL',[(x['pack'],round(x['roi'],4)) for x in special])
print('MEDIANS',stats)
print('EXPOSURE',[{k:x[k] for k in ['phase','daily_quota_windows','purchases','spend_usd']} for x in exposure if x['phase']=='三期累计'])
