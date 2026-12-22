"""Read-only, pinned-ref festival album audit. Does not read stale working TSVs."""
from pathlib import Path
import csv, io, json, hashlib, subprocess, collections, datetime

ROOT=Path(__file__).resolve().parent
REPO=Path('C:/x3-project')
REF='4bdf476d5d3941cc32aeb75b86dc6dfc6e8497f6'
NAMES=['CardGallaryBook__CardGallaryBook','CardGallaryGroup__CardGallaryGroup',
 'CardGallary__CardGallary','Shop__ShopCfg','Shop__ShopItemCfg','Shop__ShopGroupCfg',
 'Pack__Pack','Pack__PackPrice','Pack__ChainPack','Reward__Reward','Item__Item',
 'Privilege__Privilege','ActvOnline__ActvOnline','TimeCycle__TimeCycle','TimeCycle__TimePoint',
 'ActvExchange__ActvExchange','ActvTask__ActvTask','ActvLogin__ActvLogin',
 'CustomCard__CustomCard','ActvOnline__ActvGroupSchedule']
TABLES={}; META={}
for name in NAMES:
    raw=subprocess.check_output(['git','-C',str(REPO),'show',f'{REF}:gdconfig/tsv/{name}.tsv'])
    rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'))
    hi=next(i for i,r in enumerate(rows) if r and r[0] in ('Id','ID'))
    head=rows[hi]
    TABLES[name]=[dict(zip(head,r)) for r in rows[hi+1:] if r and r[0].isdigit()]
    META[name]={'sha256':hashlib.sha256(raw).hexdigest(),'row_count':len(TABLES[name])}

def idof(r): return r.get('ID',r.get('Id'))
def one(n,i): return next(r for r in TABLES[n] if idof(r)==str(i))
def arr(v): return json.loads(v or '[]')
book=one(NAMES[0],1081002)
groups=[one(NAMES[1],i) for i in arr(book['GroupID'])]
cards=[one(NAMES[2],i) for g in groups for i in arr(g['CardID'])]
rw=collections.defaultdict(list)
for r in TABLES['Reward__Reward']:rw[r['RewardID']].append(r)
items={idof(r):r for r in TABLES['Item__Item']}
def flatten(gid,seen=()):
    if str(gid) in seen: raise ValueError('cycle '+str(gid))
    out=[]
    for r in rw[str(gid)]:
        if r['ItemType']=='3':out.extend(flatten(r['ItemID'],seen+(str(gid),)))
        else:out.append({k:r.get(k,'') for k in ['ID','RewardID','ItemType','ItemID','MinNum','MaxNum','DropType','DropPara','ExtParams1','ExtParams2']})
    return out
shops=[r for r in TABLES['Shop__ShopItemCfg'] if r.get('ShopType') in ('1602','1603','1357','1358','1359','1360','1361')]
packs=[one('Pack__Pack',i) for i in range(2081001,2081007)]
for p in packs:
    p['_price']=one('Pack__PackPrice',p['Price']);p['_reward']=flatten(p['Content'])
for c in cards:
    c['_free']=flatten(c['FirstGotRewards']);c['_black']=flatten(c['BpFirstGotRewards'])
for g in groups:g['_reward']=flatten(g['RewardsFirst'])
chests=[one('Item__Item',i) for i in [230012,230013,230016,230017,230014,230018,230019,230020]]
for x in chests:
    x['_reward']=flatten(x['UseParameter']) if x['UseEffect']=='2' else []
source_rewards=[r for r in TABLES['Reward__Reward'] if r.get('ItemType')=='1' and r.get('ItemID') in ('230012','230013','230016','230017','230014')]
source_gids=sorted({r['RewardID'] for r in source_rewards})
source_refs={}
for n,rows in TABLES.items():
    if n in ('Reward__Reward','Item__Item','CardGallary__CardGallary'):continue
    hits=[r for r in rows if any(str(v) in source_gids for v in r.values()) or
          (n=='ActvExchange__ActvExchange' and r.get('ChangeItem') in ('230012','230013','230016','230017','230014'))]
    if hits:source_refs[n]=hits
out={'generated_at':datetime.datetime.now().astimezone().isoformat(),'source_ref':REF,
 'source_kind':'remote-tracking ref confirmed equal ls-remote on 2026-10-30; working tree is stale and excluded',
 'tables':META,'book':book,'groups':groups,'cards':cards,
 'star_counts':dict(collections.Counter(c['Star'] for c in cards)),
 'shops':shops,'shop_cfg':[r for r in TABLES['Shop__ShopCfg'] if idof(r) in ('1602','1603','1357','1358','1359','1360','1361')],
 'shop_group':one('Shop__ShopGroupCfg',163),'packs':packs,'chainpack':one('Pack__ChainPack',920),
 'privilege':one('Privilege__Privilege',120),'activity':one('ActvOnline__ActvOnline',106113),
 'host':one('ActvOnline__ActvOnline',106911),'chests':chests,'book_rewards':flatten(book['Rewards']),
 'source_rewards':source_rewards,'source_refs':source_refs,
 'custom_card':one('CustomCard__CustomCard',2330002),
 'schedule':[r for r in TABLES['ActvOnline__ActvGroupSchedule'] if r.get('MainActvID')=='106911' or r.get('ActvID')=='106113'],
 'exchange_activities':[r for r in TABLES['ActvOnline__ActvOnline'] if r.get('ContentID') in ('1357','1358','1359','1360','1361')],
 'missing_reward_groups':[str(i) for i in {c[k] for c in cards for k in ('FirstGotRewards','BpFirstGotRewards')} if str(i) not in rw]}
(ROOT/'配置审计_冻结版本.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'ref':REF,'cards':len(cards),'stars':out['star_counts'],'groups':[(idof(g),g['LcName']) for g in groups],'packs':[(idof(p),p['_price']['Dollar'],p['Content']) for p in packs],'source_reward_groups':source_gids,'missing':out['missing_reward_groups']},ensure_ascii=False,indent=2))
