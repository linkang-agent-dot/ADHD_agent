"""钓鱼数值收口：冻结读源、三目标预算与显式购包路径，不写游戏配置。"""
from pathlib import Path
import collections, csv, io, itertools, json, math, subprocess, hashlib
import numpy as np
from target_rewards import HIT_REWARDS,COMPLETE_REWARDS,ROUND_REWARDS,reward_record
from token_value_basis import coin_recovery_usd,official_unit_usd

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'收口_20261109'
REF='80583a252f8054c89636c6c529ddefee6afad839'
N=1000

def save(name,data):
    (OUT/name).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')

def table(name):
    raw=subprocess.check_output(['git','-C',r'C:\x3-project','show',f'{REF}:gdconfig/tsv/{name}.tsv'])
    rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'))
    return [{k:v for k,v in zip(rows[5],r) if k} for r in rows[6:] if r and r[0].isdigit()]

def main():
    OUT.mkdir(exist_ok=True)
    model=json.loads((ROOT/'evidence/model.json').read_text(encoding='utf-8'))
    design=json.loads((ROOT/'纪念卡与英雄皮肤_20261106/设计数据.json').read_text(encoding='utf-8'))
    revision=json.loads((ROOT/'单渔场图鉴阶段投放_20261106/图鉴阶段_当前调整.json').read_text(encoding='utf-8'))
    fish=[f for f in model['fish'] if f['farm']==21760001]
    fish.sort(key=lambda f:f['id'])
    index={f['id']:i for i,f in enumerate(fish)}
    points=np.array([f['point'] for f in fish]);qualities=np.array([f['quality'] for f in fish])
    rebates=np.array([f['bait'] for f in fish])
    levels=[r for r in model['pool_model'] if r['farm']==21760001]
    thresholds=np.array([r['threshold'] for r in levels])
    drops=table('ActvFishingGameDrop__ActvFishingGameDrop')
    rules=table('ActvFishingGameOrderRule__ActvFishingGameOrderRule')
    orderp=np.array([100,50,10])/160
    qweights={q:np.array([int(next(r for r in rules if r['RuleKind']=='FISH_QUALITY_WEIGHT' and int(r['OrderQuality'])==q)[f'FishQuality{i}Weight']) for i in range(1,5)]) for q in [1,2,3]}
    pools=[]
    for level in levels:
        rows=[r for r in drops if int(r['PoolID'])==level['pool']]
        ids=np.array([index[int(r['FishID'])] for r in rows])
        p=np.array([int(r['Weight']) for r in rows],dtype=float);p/=p.sum()
        fullp={int(i):float(v) for i,v in zip(ids,p)}
        counts=collections.Counter(map(int,qualities[ids]));targetdist={}
        for oq in [1,2,3]:
            values=[];masses=[]
            for triple in itertools.combinations(map(int,ids),3):
                mass=0.
                for ordered in itertools.permutations(triple):
                    left=counts.copy();prob=1.
                    for f in ordered:
                        q=int(qualities[f]);den=sum(qweights[oq][j-1] for j,n in left.items() if n)
                        prob*=float(qweights[oq][q-1])/den/left[q]
                        left[q]-=1
                    mass+=prob
                if mass>0:values.append(triple);masses.append(mass)
            assert abs(sum(masses)-1)<1e-9,(level,oq,sum(masses))
            targetdist[oq]=(values,np.cumsum(masses))
        pools.append((ids,np.cumsum(p),fullp,targetdist))
    # Exact renewal calculation at fixed levels, three distinct targets, no batch spillover.
    analytical=[]
    for li,level in enumerate(levels):
        ids,cdf,p,dist=pools[li]
        for batch in [1,5,10,50]:
            times=[];target_cost=[]
            for oq in [1,2,3]:
                triples,cum=dist[oq];weights=np.diff(np.r_[0,cum]);et=0.;lost=0.
                for triple,w in zip(triples,weights):
                    probs=[p[i] for i in triple]
                    # Inclusion-exclusion for E[max(first-appearance batch)].
                    actions=0.
                    for size in [1,2,3]:
                        for subset in itertools.combinations(probs,size):
                            actions+=(-1)**(size+1)/(1-(1-sum(subset))**batch)
                    et+=w*actions*batch;lost+=w*sum(points[i] for i in triple)
                times.append(et);target_cost.append(lost)
            t=float(orderp@times);lost=float(orderp@target_cost)
            # The former 67.5/135/270 round EV is represented by integers 68/135/270.
            award=float(orderp@np.array(ROUND_REWARDS))
            ordinary=level['point_per_bait']-lost/t
            analytical.append(dict(level=level['level'],batch=batch,mean_baits_per_round=t,
                ordinary_point_per_bait=ordinary,target_reward_per_round=award,
                proposed_coin_per_bait_before_rod=ordinary+award/t,
                q_round_baits=times,definition='fixed level renewal; three distinct targets; one round maximum per batch; excludes one sold fish per new target; before integer payout rounding'))
    save('三目标_不重复精算.json',analytical)
    print('Analytical',[(x['level'],x['batch'],round(x['mean_baits_per_round'],2),round(x['proposed_coin_per_bait_before_rod'],3)) for x in analytical if x['level'] in [1,8]],flush=True)
    # Explicit portfolios, not predictions of observed R-level spend/behaviour.
    supplements={p['id']:p for p in model['packs'] if 4903077<=p['id']<=4903084}
    sup=supplements[4903081]
    print('Supplement',sup,flush=True)
    paths=[dict(name='免费',rod=0,ach=0,bp=0,pig=0,sup=0),
           dict(name='小R示例',rod=1,ach=0,bp=1,pig=1,sup=0),
           dict(name='中R示例',rod=3,ach=4,bp=1,pig=1,sup=0),
           dict(name='大R示例',rod=3,ach=6,bp=1,pig=1,sup=1),
           dict(name='超R示例',rod=3,ach=6,bp=1,pig=1,sup=8)]
    rod=[dict(cost=0,bait=0,assist=0,gems=0,vip=0,batch=1,mult=1),
         dict(cost=4.99,bait=5,assist=0,gems=2500,vip=25,batch=5,mult=1.2),
         dict(cost=24.98,bait=25,assist=2,gems=12500,vip=125,batch=10,mult=1.6),
         dict(cost=49.99,bait=85,assist=8,gems=37500,vip=375,batch=50,mult=2)]
    stage_goals=np.array([s['target_unique_fish'] for s in revision['active_stages']])
    stagecards=np.array([s['target_goods'].get('NEW_FISH_CARD',0) for s in revision['active_stages']])
    stagetrust=np.array([s['target_goods'].get('52003',0) for s in revision['active_stages']])
    rng=np.random.default_rng(20261109)
    scenarios=[]
    basevalue=json.loads((ROOT/'sources/per_bait/官方完整道具价值摘录.json').read_text(encoding='utf-8'))
    unit={i:v['gems']/500 for i,v in basevalue.items() if isinstance(v.get('gems'),(int,float))}
    more=json.loads((ROOT/'sources/per_bait/整活动价值复核.json').read_text(encoding='utf-8'))
    unit.update({i:v['gems']/500 for i,v in more['valuations'].items() if v['gems'] is not None})
    shop=json.loads((ROOT/'evidence/per_bait_value.json').read_text(encoding='utf-8'))['fish_shop']
    maxcoins=150000
    wallet=np.arange(maxcoins+1)*coin_recovery_usd()
    for offer in shop:
        if offer['known_unit_gems'] is None:continue
        cost=offer['x3_price'];value=offer['known_unit_gems']/500*offer['x3_quantity'];left=offer['x3_limit'];power=1
        while left:
            n=min(power,left);left-=n;power*=2;c=n*cost
            if c<=maxcoins:wallet[c:]=np.maximum(wallet[c:],wallet[:-c]+value*n)
    def V(c):
        assert 0<=int(c)<=maxcoins,c
        return float(wallet[int(c)])
    old_v2=json.loads((ROOT/'evidence/x3_design_v2.json').read_text(encoding='utf-8'))
    cumtiers=old_v2['cumulative']['tiers'];keyval=old_v2['cumulative']['key_known_usd_reference']
    for path in paths:
        rr=rod[path['rod']];out=[]
        for player in range(N):
            bait=64+275*path['bp']+rr['bait']+int(sup['bait'])*path['sup']
            aid=5*path['bp']+rr['assist']+int(sup['contents'].get('9201071',0))*path['sup']
            cash=rr['cost']+9.99*path['bp']+sup['price']*path['sup']
            gems=rr['gems']+int(sup['contents'].get('1002',0))*path['sup']
            vip=rr['vip']+int(sup['contents'].get('2022',0))*path['sup']
            recharge=(500 if path['rod']==3 else 50 if path['rod']==1 else 250 if path['rod']==2 else 0)+100*path['bp']+1000*path['sup']
            caught=0;seen=set();paidach=0;acard=0;pigpaid=False;coins=0;rounds=0
            def targets(li):
                oq=int(np.searchsorted(np.cumsum(orderp),rng.random()))+1
                triple,cum=pools[li][3][oq]
                return oq,set(triple[int(np.searchsorted(cum,rng.random()))])
            oq,wanted=targets(0);hits=set()
            while bait>0:
                li=int(np.searchsorted(thresholds,caught,side='right')-1)
                ids,cdf,p,dist=pools[li];batch=min(bait,rr['batch'])
                draws=ids[np.searchsorted(cdf,rng.random(batch))].copy()
                # Use a paid assistance item only when it can fill a missing unlocked species.
                missing=[int(i) for i in ids if int(i) not in seen]
                if aid and missing:
                    draws[0]=min(missing,key=lambda i:p[i]);aid-=1
                fresh=set(map(int,draws))&wanted-hits
                ordinary=int(points[draws].sum())-sum(int(points[i]) for i in fresh)
                target=len(fresh)*HIT_REWARDS[oq-1]
                hits.update(fresh)
                if hits==wanted:
                    target+=COMPLETE_REWARDS[oq-1];rounds+=1
                coins+=math.floor((ordinary+target)*rr['mult']+1e-8)
                if hits==wanted:oq,wanted=targets(li);hits=set()
                bait-=batch;caught+=batch
                new=set(map(int,draws))-seen;seen.update(new);bait+=sum(int(rebates[i]) for i in new)
                if path['pig'] and not pigpaid and caught>=20:
                    pigpaid=True;bait+=50;cash+=2.99;gems+=1503;vip+=15;recharge+=30
                while paidach<path['ach'] and caught>=design['packs'][paidach]['successful_fish']:
                    ap=design['packs'][paidach];bait+=ap['bait'];cash+=ap['usd'];gems+=ap['gem'];vip+=ap['vip'];acard+=ap['card']
                    recharge+=[20,50,100,200,500,1000][paidach];paidach+=1
                assert caught<20000
            count=len(seen);gcard=int(stagecards[stage_goals<=count].sum());trust=int(stagetrust[stage_goals<=count].sum())
            # One wallet, two mutually-exclusive allocation policies. No prices invented for card/skin/interaction.
            left=coins;buycard=0
            for price,limit in [(320,3),(800,7)]:
                for _ in range(limit):
                    if acard+gcard+buycard>=20 or left<price:break
                    left-=price;buycard+=1
            interaction=left>=2800
            if interaction:left-=2800
            direct=gems*unit['1002']+vip*unit['2022']+10*official_unit_usd(11004)+trust*unit['52003']
            keys=max((t['keys_cumulative'] for t in cumtiers if t['points']<=recharge),default=0)
            keyusd=keys*keyval
            out.append(dict(cash=cash,catches=caught,coins=coins,species=count,graph_card=gcard,achievement_card=acard,
                shop_card=buycard,total_card=acard+gcard+buycard,interaction=interaction,left=left,trust=trust,
                rounds=rounds,paid_achievement=paidach,unused_assistance=aid,direct=direct,
                material_route_usd=V(coins),special_route_material_usd=V(left),keys=keys,key_usd=keyusd,
                gross_known_usd=direct+V(left)+keyusd,isolated_known_usd=direct+V(left)))
        def avg(k):return float(np.mean([o[k] for o in out]))
        cost=avg('cash')
        result=dict(path=path,players=N,cash_usd=cost,mean={k:avg(k) for k in out[0]},
            coin_p10_p50_p90=[float(v) for v in np.quantile([o['coins'] for o in out],[.1,.5,.9])],
            card20_rate=avg('total_card')/20 if False else float(np.mean([o['total_card']>=20 for o in out])),
            interaction_rate=avg('interaction'),skin_owned=path['rod']==3,
            known_roi_including_shared_cumulative=avg('gross_known_usd')/cost if cost else None,
            known_roi_fishing_only=avg('isolated_known_usd')/cost if cost else None)
        scenarios.append(result);print(path['name'],round(cost,2),round(avg('catches')),round(avg('coins')),round(avg('total_card'),2),round(avg('interaction'),3),flush=True)
    source_manifest={
        'ref':REF,'players_per_path':N,'seed':20261109,
        'source_model_sha256':hashlib.sha256((ROOT/'evidence/model.json').read_bytes()).hexdigest(),
        'status':'DRAFT_TARGET_AMOUNTS_NOT_USER_APPROVED',
        'target_proposal':{'round_quality_weights':[100,50,10],**reward_record(),
            'weighted_mean':101.5625,'old_round_mean':101.25,
            'note':'requires code to choose reward by ROUND quality, not fish quality; exclude one ordinary fish sale per new target; rod multiplier once on total gain'},
        'paths':scenarios,
        'assumptions':['Seven-day all non-fishing BP tasks completed; 64 free bait available as end-period budget, not D1 grant.',
            'All catches successful; paid rod levels fixed before fishing. All first-catch rebates claimed immediately.',
            'Achievement six-pack proposal is unchanged from prior HTML and bought only after actual success-count gates.',
            'Full-buy gives all three rod packs: 85 bait, 8 assistance, 37500 diamonds, 375 VIP items; confirmed against chain semantics separately.',
            'Batch locks fish pool at action start, supports one target round per batch, same species one hit. Refresh uses pre-increment level as snapshot code.',
            'Assistance replaces first fish only, consumes one bait as usual, fills rarest missing unlocked species.',
            'Exchange policy upgrades card first to 20, then interaction item, then bounded optimal known materials. Compare material-only route separately, never add both.',
            'Unknown dollar values (card, skin, interaction, fishing convenience, unused assistance) excluded; paid cash is not reduced by diamonds/VIP.',
            'Rank prizes not guaranteed and excluded. Existing cumulative is a shared bonus and reported separately; whitelist/window must be implemented before using it.',
            'R labels are illustrative purchase routes, not observed official R-level forecasts; sample uncertainty is not real-player-behaviour uncertainty.']}
    save('整期路径_试算.json',source_manifest)
    selected={}
    selections={
      'ActvFishingGameRod__ActvFishingGameRod':lambda r:True,
      'ActvFishingGameCfg__ActvFishingGameCfg':lambda r:r['ID']=='21219100',
      'ActvFishingGameOrderRule__ActvFishingGameOrderRule':lambda r:True,
      'Pack__ChainPack':lambda r:r['ID']=='960',
      'Pack__AchievePack':lambda r:any(x in str(r) for x in ['4903063','4903064']),
      'ActvFishingGameRank__ActvFishingGameRank':lambda r:True,
      'ActvFishingGameMilestone__ActvFishingGameMilestone':lambda r:r['FarmID']=='21760001',
      'ActvFishingGameRetake__ActvFishingGameRetake':lambda r:True,
      'Item__Item':lambda r:r['ID'] in ['9201070','9201077','9201071'],
      'ActvOnline__ActvOnline':lambda r:r['ID'] in ['10072106','10072107','10072108','10072109','100652'],
    }
    for name,predicate in selections.items():selected[name]=[r for r in table(name) if predicate(r)]
    save('当前字段_冻结摘录.json',{'ref':REF,'tables':selected})

if __name__=='__main__':main()
