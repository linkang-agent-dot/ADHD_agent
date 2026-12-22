"""Frozen lucky-box full material ledger vs slot proposal. KB writes only.
The valued-material lower bound names every unpriced output; never invents prices.
Separate core purchase routes, optional recharge/daily/BP, and conditional ranks.
"""
from pathlib import Path
from collections import defaultdict,Counter
import ast,csv,io,json,os,subprocess,hashlib,math
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
V1=ROOT.parent
WT=Path(r'C:\x3p-wt-slot-r6-20261104')
GPU=500
ENV=dict(os.environ,GIT_OPTIONAL_LOCKS='0')
SEED=37911700
TRIALS=100000

def h(raw):return hashlib.sha256(raw).hexdigest()
def git(*args):
    r=subprocess.run(['git','-C',str(WT),*args],capture_output=True,env=ENV)
    assert r.returncode==0,r.stderr
    return r.stdout
def dump(name,data):
    (ROOT/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

ROOT.mkdir(parents=True,exist_ok=True)
bundle_path=ROOT/'source_bundle.json'
if bundle_path.exists():
    src=json.loads(bundle_path.read_text(encoding='utf-8'))
else:
    src={'cfg_commit':git('rev-parse','origin/dev_festival').decode().strip(),
         'recharge_commit':git('rev-parse','origin/dev_festival_11').decode().strip(),
         'tables':{},'source_sha256':{}}
    names=['ActvOnline__ActvOnline.tsv','ActvCrafting__ActvCrafting.tsv',
           'ActvCrafting__ActvCraftingReward.tsv','ActvCrafting__ActvCraftingOtherReward.tsv',
           'ActvExchange__ActvExchange.tsv','Reward__Reward.tsv','Pack__Pack.tsv',
           'Pack__PackPrice.tsv','Pack__ChainPack.tsv','Rank__RankCfg.tsv',
           'Rank__RankRewardSlotCfg.tsv','ActvTask__ActvTask.tsv',
           'ActvBattlePassScore__BattlePassScore.tsv','ActvBattlePassScore__BattlePassScoreReward.tsv',
           'ActvKVKTask__ActvKvkTask.tsv','Item__Item.tsv','Shop__ShopItemCfg.tsv']
    for name in names:
        raw=git('show',src['cfg_commit']+':gdconfig/tsv/'+name)
        rr=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'))
        key='Id' if name=='Pack__PackPrice.tsv' else 'ID'
        hi=next(i for i,r in enumerate(rr) if r and r[0]==key)
        src['tables'][name]=[{k:v for k,v in zip(rr[hi],r) if k and v} for r in rr[hi+1:] if r and r[0].isdigit()]
        src['source_sha256'][name]=h(raw)
    # Latest already-split recharge group and whitelist; never reproduce the old shared629 bug.
    for name in ['ActvOnline__ActvOnline.tsv','ActvTask__ActvTask.tsv']:
        raw=git('show',src['recharge_commit']+':gdconfig/tsv/'+name)
        rr=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'));hi=next(i for i,r in enumerate(rr) if r and r[0]=='ID')
        src['tables']['recharge/'+name]=[{k:v for k,v in zip(rr[hi],r) if k and v} for r in rr[hi+1:] if r and r[0].isdigit()]
        src['source_sha256']['recharge/'+name]=h(raw)
    # Evidence for fixed Product+1 and SReward being logging only, not pool removal.
    rel='server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.Crafting.cs'
    code=git('show',src['cfg_commit']+':'+rel).decode('utf-8-sig')
    assert '{ craftingCfg.Product, req.num }' in code and 'RandomUtils.GetWeightRandom' in code
    src['crafting_code_sha256']=h(code.encode())
    src['fixed_product_per_open']=1
    src['SReward_changes_pool']=False
    dump('source_bundle.json',src)

T=src['tables']
rw=defaultdict(list)
for r in T['Reward__Reward.tsv']:rw[r['RewardID']].append(r)
packs={r['ID']:r for r in T['Pack__Pack.tsv']}
price={r['Id']:r for r in T['Pack__PackPrice.tsv']}
ao={r['ID']:r for r in T['ActvOnline__ActvOnline.tsv']}
rcao={r['ID']:r for r in T['recharge/ActvOnline__ActvOnline.tsv']}
craft={r['ID']:r for r in T['ActvCrafting__ActvCrafting.tsv']}
chain={r['ID']:r for r in T['Pack__ChainPack.tsv']}
item={r['ID']:r for r in T['Item__Item.tsv']}
unit=dict(json.loads((V1/'计算结果.json').read_text(encoding='utf-8'))['unit'])
# Same anchors for both sides; known values only. Official snapshot dates are explicit.
unit.update({'11002':40,'11003':400,'11015':2400,'11025':2400,'11035':2400,
             '19002':250,'5003':50,'1015':.01,'1008':.01})
unit_sources={
 '11003':'10-30 official workbook item row529=400; old script500 superseded',
 '11015/11025/11035':'10-30 official workbook rows537/543/549=2400',
 '11002/19002/5003':'Shop30014/30016/30008 gem prices40/250/50',
 '1015':'Pure packs10196-10199:1m/19.99 ...5m/99.99, nominal50000 units/USD =>.01gem',
 '166004/166006/55000/154002':'NO transaction anchor: listed separately; not silently guessed from face value'}

def qty(r):
    assert not r.get('MaxNum') or r.get('MaxNum')==r.get('MinNum'),('random amount needs expansion',r)
    return int(r.get('MinNum') or 0)
def reward(rid,mult=1):
    out=Counter()
    for r in rw.get(str(rid),[]):
        assert r.get('ItemType')=='1' and r.get('DropType')=='1',(rid,r)
        out[r['ItemID']]+=qty(r)*mult
    return out
def packinfo(pid):
    p=packs[str(pid)];pr=price.get(p.get('Price',''),{})
    return {'id':p['ID'],'cents':int(pr.get('Dollar',0)),'points':int(pr.get('Points',0)),
            'limit':int(p.get('BuyCount') or 0),'reward':dict(reward(p['Content']))}
def valued(inv):return sum(unit.get(i,0)*n for i,n in inv.items())
def unknown(inv):return {i:n for i,n in inv.items() if i not in unit and n}

def shop_lookup(product,max_budget,shop_cid):
    rows=[r for r in T['ActvExchange__ActvExchange.tsv'] if r.get('NeedItem')==product and r.get('ContentID')==shop_cid]
    # One active exchange content per period; not a union of future shops.
    contents={r['ContentID'] for r in rows};assert len(contents)==1,(product,contents)
    dp=np.zeros(max_budget+1,dtype=np.float64);selected=[];unpriced=[]
    for r in rows:
        iid=r['ChangeItem'];cost=int(r['NeedItemNum']);num=int(r['ChangeItemNum']);lim=int(r.get('Limit') or 0)
        assert cost>0 and lim>0,('must verify unlimited semantics first',r)
        if iid not in unit:
            unpriced.append({**r,'reason':'cosmetic/collection/unpriced material; quantity retained separately'});continue
        # bounded knapsack, binary split; dp means best value attainable with <=budget.
        lim=min(lim,max_budget//cost); k=1
        while lim:
            n=min(k,lim);c=n*cost;v=n*num*unit[iid]
            dp[c:]=np.maximum(dp[c:],dp[:-c]+v)
            lim-=n;k*=2
        selected.append(r)
    assert np.all(np.diff(dp)>=-1e-7)
    return dp,selected,unpriced

def route_anchor(cid,budget_cents,days=7):
    c=craft[cid];key=c['Consume'];cand=[]
    for p in packs.values():
        if p.get('PackType')=='30' and p.get('ContentID') in {cid, next(k for k,v in ao.items() if v.get('ContentID')==cid and v.get('ActvType')=='15')}:
            pi=packinfo(p['ID'])
            if pi['cents']>0 and pi['reward'].get(key,0)>0:cand.append(pi)
    # Fixed-price benchmark: take the49.99 anchor once/four times; don't claim globally optimal.
    anchor=packinfo({'1518':'130066','1519':'130066','1520':'130089','1521':'130112'}[cid])
    assert anchor['cents']==4999 and anchor['reward'].get(key)==200
    count=budget_cents//4999; total=Counter();purchased=[]
    for d in range(days):
        if d<count:
            total.update(anchor['reward']);purchased.append((d+1,anchor['id']))
    # Budgets used here: up to12 anchors, repeat on last day if more than7.
    for _ in range(max(0,count-days)):
        total.update(anchor['reward']);purchased.append((days,anchor['id']))
    a=next(v for v in ao.values() if v.get('ContentID')==cid and v.get('ActvType')=='15')
    head=packinfo(chain[a['ChainPackID']]['PackList'].split('|')[0]);assert head['cents']==0
    total.update({k:v*days for k,v in head['reward'].items()})
    return {'spent_cents':count*4999,'items':total,'purchased':purchased,'route':'49.99 anchor benchmark +7 unconditional chain heads'}

def route_prefix(cid,budget_cents,days=7):
    a=next(v for v in ao.values() if v.get('ContentID')==cid and v.get('ActvType')=='15');ids=chain[a['ChainPackID']]['PackList'].split('|')
    # Feasible UI route: finish all BuyCount of a tier before subsequent free tier.
    # Greedy breadth-first through paid tiers across days, preserving every predecessor.
    inventories=[Counter() for _ in range(days)];indexes=[0]*days;counts=[0]*days
    bought=[];spent=0
    def claim(d):
        while indexes[d]<len(ids):
            pi=packinfo(ids[indexes[d]])
            if pi['cents']:break
            inventories[d].update(pi['reward']);indexes[d]+=1;counts[d]=0
    for d in range(days):claim(d)
    while True:
        legal=[]
        for d in range(days):
            if indexes[d]>=len(ids):continue
            pi=packinfo(ids[indexes[d]])
            if spent+pi['cents']<=budget_cents:
                # earliest tiers first across days, then day; no global optimum claim.
                legal.append((indexes[d],d,pi))
        if not legal:break
        _,d,pi=min(legal,key=lambda t:(t[0],t[1]));spent+=pi['cents'];inventories[d].update(pi['reward']);bought.append((d+1,pi['id']));counts[d]+=1
        if counts[d]>=pi['limit']:
            indexes[d]+=1;counts[d]=0;claim(d)
    # Spend feasible remaining budget on unlimited4.99 anchor; avoids comparing44.92 vs49.99 as if equal cash.
    low=packinfo({'1518':'130063','1519':'130063','1520':'130086','1521':'130109'}[cid])
    assert low['cents']==499 and low['limit']==0
    while spent+low['cents']<=budget_cents:
        inventories[-1].update(low['reward']);bought.append((days,low['id']));spent+=low['cents']
    total=Counter()
    for inv in inventories:total.update(inv)
    return {'spent_cents':spent,'items':total,'purchased':bought,'route':'7-day sequential UI-prefix feasible route; not an optimizer'}

def add_attached(route,cid,enabled):
    route={**route,'items':Counter(route['items'])}
    if not enabled:return route
    key=craft[cid]['Consume'];rc_tasks=T['recharge/ActvTask__ActvTask.tsv']
    applicable=[]
    for a in rcao.values():
        if a.get('ActvType')!='5':continue
        ts=[r for r in rc_tasks if r.get('ContentID')==a.get('ContentID')]
        if any(reward(r['Reward']).get(key,0) for r in ts):applicable.append((a,ts))
    # A period may share a currency across later phases; choose earliest matching same-parent group.
    parent=next(v for v in ao.values() if v.get('ContentID')==cid and v.get('ActvType')=='15')
    applicable=[a for a in applicable if a[0].get('GroupId')==parent.get('GroupId')]
    if cid=='1521':applicable=[a for a in applicable if a[0]['ID']=='100652']
    if len(applicable)>1:applicable=sorted(applicable,key=lambda a:a[0]['ID'])[:1]
    rc=[]
    for a,ts in applicable:
        whitelist=set(a.get('RechargePointPackWhitelist','').split('|'));points=sum(packinfo(pid)['points'] for _,pid in route['purchased'] if pid in whitelist)
        for r in ts:
            if points>=int(r['Count']):route['items'].update(reward(r['Reward']));rc.append(r['ID'])
    # Black Friday daily39 source is known; eligibility by actual PackPrice tier, not revenue/10.
    daily=[]
    if cid=='1521':
        rows=[r for r in T['ActvKVKTask__ActvKvkTask.tsv'] if r.get('Group')=='3908']
        for r in rows:
            assert r['TaskType']=='901' and r['Count']=='1'
            min_cents=int(price[r['Parameter1']]['Dollar'])
            for day in sorted({d for d,p in route['purchased'] if packinfo(p)['cents']>=min_cents}):
                route['items'].update(reward(r['Reward']));daily.append(day)
    route['recharge_tasks']=rc;route['daily_days']=daily
    return route

def box_case(cid,route,seed):
    c=craft[cid];key=c['Consume'];med=c['Product'];n=int(route['items'][key])//int(c['ItemNum'])
    rs=[r for r in T['ActvCrafting__ActvCraftingReward.tsv'] if r['Group']==c['RewardGroup']]
    tw=sum(int(r['Weight']) for r in rs);p=np.array([int(r['Weight'])/tw for r in rs]);rng=np.random.default_rng(seed)
    counts=rng.multinomial(n,p,size=TRIALS)
    rand_med=np.zeros(TRIALS,dtype=np.int64);direct_ev=0.;pool_unpriced={};stages=Counter()
    for j,r in enumerate(rs):
        iid=r['ItemID'];num=int(r['ItemNum'])
        if iid==med:rand_med+=counts[:,j]*num
        elif iid in unit:direct_ev+=n*p[j]*num*unit[iid]
        else:pool_unpriced[iid]=float(n*p[j]*num)
    for r in T['ActvCrafting__ActvCraftingOtherReward.tsv']:
        if r['Group']==c['OtherRewardGroup'] and n>=int(r['NeedTime']):stages.update(reward(r['RewardID']))
    initial=Counter(route['items']);initial.pop(key,None);stage_med=stages.pop(med,0);initial_med=initial.pop(med,0)
    fixed=n # Source code Product quantity=number of opens, not optional.
    medals=rand_med+fixed+stage_med+initial_med
    shop_cid={'1518':'1346','1519':'1347','1520':'1352','1521':'1357'}[cid]
    dp,priced,unpriced=shop_lookup(med,int(medals.max()),shop_cid)
    exchanged=dp[medals];direct=direct_ev+valued(stages)+valued(initial)
    total=direct+exchanged;cash=route['spent_cents']/100
    vip=initial.get('2022',0)*unit['2022'];diam=initial.get('1002',0)
    materials=total-vip-diam
    return {'cid':cid,'opens':n,'spent_usd':cash,'route':route['route'],'purchased':route['purchased'],
        'raw_supply':dict(route['items']),'recharge_tasks':route.get('recharge_tasks',[]),'daily_days':route.get('daily_days',[]),
        'pool_total_weight':tw,'fixed_medals':fixed,'random_medal_ev_per_open':float(sum(p[j]*int(r['ItemNum']) for j,r in enumerate(rs) if r['ItemID']==med)),
        'pool_valued_nonmedal_ev_per_open':direct_ev/n,'pool_unpriced_expected':pool_unpriced,'stage_items_excluding_medals':dict(stages),'stage_medals':stage_med,
        'medals_mean':float(medals.mean()),'exchange_value_mean':float(exchanged.mean()),'exchange_value_se':float(exchanged.std(ddof=1)/math.sqrt(TRIALS)),
        'exchange_selected_priced_shelves':priced,'exchange_unpriced_shelves':unpriced,'unpriced_initial':unknown(initial),'unpriced_stage':unknown(stages),
        'material_gems_mean':float(materials.mean()),'diamonds':diam,'vip_gems':vip,
        'roi_material_only_lower':float(materials.mean())/(cash*GPU),
        'roi_no_vip_lower':float((total-vip).mean())/(cash*GPU),'roi_with_vip_lower':float(total.mean())/(cash*GPU),
        'trials':TRIALS,'se_of_roi':float(exchanged.std(ddof=1)/math.sqrt(TRIALS))/(cash*GPU),
        'shop_method':'bounded integer knapsack, E[value(random medals)], not value(E[medals]); unpriced shelves not assigned fake0 value',
        'unpriced_is_excluded_from_scalar_not_assumed_worthless':True}

cases=[]
for cid in ['1518','1519','1520','1521']:
    for budget in [4999,19996,59994]:
        for route_name,func in [('anchor',route_anchor),('prefix',route_prefix)]:
            route=func(cid,budget)
            if not route['spent_cents']:continue
            # Core complete outputs and attached-activities scenario both visible.
            for attached in ([False,True] if cid=='1521' else [False]):
                route2=add_attached(route,cid,attached)
                result=box_case(cid,route2,SEED+int(cid)+budget+(1 if attached else 0))
                result.update({'budget_usd':budget/100,'route_name':route_name,'attached_enabled':attached})
                cases.append(result)

# Slot option screening: no purchase/implementation changes. Same valuation, full7days.
v1=json.loads((V1/'计算结果.json').read_text(encoding='utf-8'))
slot_options=[]
for rate,nums in [(4,[20,40,80,200,400]),(5,[25,50,100,250,500]),(6,[30,60,120,300,600])]:
    for cost in [1,2,3,5]:
        for q in [1,4,12]:
            cash=q*49.99;paid=q*nums[3];n=(paid+35)//cost
            # Identical v1 materials and shop; stages rescaled later only after option selection.
            ev=v1['main_ev_items_per_spin'];e=n*ev['COIN']+700+120
            ex=min(e,7200)*6.25+max(0,e-7200)*3.125
            mat=n*sum(ev[i]*unit[i] for i in ['19003','4302','52003'])+ex+1500
            slot_options.append({'coins_per_usd_nominal':rate,'cost_per_spin':cost,'spent_usd':cash,'spins':n,
                'roi_no_vip_material_upper_plus_diamonds':(mat+q*25000)/(cash*GPU),
                'roi_with_vip_upper':(mat+q*75000)/(cash*GPU),'daily_assumption':'max700E, conservative upper; not actual daily EV'})

# Raw published actuals: aggregate only, no user identifiers in output.
actual_path=Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_万圣_福箱对比周年两期_20261026/box3_raw.json')
raw=json.loads(actual_path.read_text(encoding='utf-8'));actuals={}
for name,d in raw.items():
    spend={str(r['user_id']):float(r['total']) for r in d['buy']}
    eligible=sorted([r for r in d['opens'] if r['opens']>=2500],key=lambda r:-r['opens'])
    top=eligible[:20];top_spend=[spend.get(str(r['user_id']),0) for r in top]
    near=[spend.get(str(r['user_id']),0) for r in d['opens'] if 5000<=r['opens']<6000]
    actuals[name]={'window':d.get('win'),'servers':d.get('n_srv'),'rank_eligible_count':len(eligible),
        'top20_count':len(top),'top20_spend_median':float(np.median(top_spend)) if top else None,
        'rank20_opens':top[-1]['opens'] if len(top)==20 else None,'rank20_full_window_spend':top_spend[-1] if len(top)==20 else None,
        '5000_5999_open_users':len(near),'5000_5999_full_window_spend_min_median_max':([min(near),float(np.median(near)),max(near)] if near else None),
        'price_semantics':'actual full-window line spend of recipients/participants, not spend up to acquisition time or guaranteed minimum'}

# Raw evidence for every price/pool/stage/rank; these can be recomputed without a live branch.
facts={}
for cid in ['1518','1519','1520','1521']:
    c=craft[cid];a=next(v for v in ao.values() if v.get('ContentID')==cid and v.get('ActvType')=='15')
    ranks=[a.get('RankID'),c.get('ServerRank')];facts[cid]={'ao':a,'crafting':c,
      'pool':[r for r in T['ActvCrafting__ActvCraftingReward.tsv'] if r['Group']==c['RewardGroup']],
      'stages':[dict(r,items=dict(reward(r['RewardID']))) for r in T['ActvCrafting__ActvCraftingOtherReward.tsv'] if r['Group']==c['OtherRewardGroup']],
      'chain':[packinfo(pid) for pid in chain[a['ChainPackID']]['PackList'].split('|')],
      'ranks':[{**r,'slots':[dict(s,items=dict(reward(s['RewardID']))) for s in T['Rank__RankRewardSlotCfg.tsv'] if s['RankType']==r['ID']]} for r in T['Rank__RankCfg.tsv'] if r['ID'] in ranks]}

dump('福箱完整材料账.json',{'status':'DRAFT_BEFORE_REVIEW','GPU':GPU,'unit':unit,'extra_unit_sources':unit_sources,
    'cfg_commit':src['cfg_commit'],'recharge_commit':src['recharge_commit'],'cases':cases,'facts':facts,
    'slot_options':slot_options,'actuals':actuals,'actuals_source':str(actual_path),'actuals_source_sha256':h(actual_path.read_bytes()),
    'scope':'all modeled route outputs: paid/free supply +fixed product +random pool +all reached stages +integer limited exchange +pack gems/VIP; optional attached recharge/daily visible; rank/BP conditional not universally granted',
    'unpriced_outputs':'skins/frames/collection boxes/interaction tokens and unanchored material shelves are listed, never fabricated; scalar is complete valued-material lower bound, not full subjective utility',
    'not_runtime_evidence':True,'seed':SEED})
print(json.dumps({'cfg':src['cfg_commit'],'cases':[{k:c[k] for k in ['cid','budget_usd','route_name','attached_enabled','opens','spent_usd','roi_no_vip_lower','roi_with_vip_lower']} for c in cases if c['cid']=='1521'],
    'screen_options':slot_options,'actuals':actuals},ensure_ascii=False,indent=2))
