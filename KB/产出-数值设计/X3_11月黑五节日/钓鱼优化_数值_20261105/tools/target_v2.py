"""11-06用户新口径：三目标按轮摊销，鱼消耗，饵/币新回收；串联BP罐累充榜。"""
import json,math,itertools,collections,functools
import numpy as np
from research import ROOT,save
from calculate import x3,rewards

@functools.lru_cache(None)
def completion(pattern,batch,merge_duplicates=False):
    ps=tuple(x[0] for x in pattern)
    limits=tuple(1 if merge_duplicates else x[1] for x in pattern)
    k=len(ps);dist=[]
    for mask in range(1<<k):
        absent=sum(ps[i] for i in range(k) if not mask>>i&1)
        val=0.
        sub=mask
        while True:
            val+=(-1)**sub.bit_count()*max(0.,1-absent-sum(ps[i] for i in range(k) if sub>>i&1))**batch
            if not sub:break
            sub=(sub-1)&mask
        dist.append((mask,max(0.,val)))
    norm=sum(v for _,v in dist);dist=[(m,v/norm) for m,v in dist]
    @functools.lru_cache(None)
    def E(state):
        if state==limits:return 0.
        selfp=0.;rest=0.
        for mask,p in dist:
            if p<1e-14:continue
            nxt=tuple(min(limits[i],state[i]+int(bool(mask>>i&1))) for i in range(k))
            if nxt==state:selfp+=p
            else:rest+=p*E(nxt)
        return (1+rest)/(1-selfp)
    return E((0,)*k)

def calculate():
    M=json.loads((ROOT/'evidence/model.json').read_text('utf-8'))
    B=json.loads((ROOT/'evidence/per_bait_value.json').read_text('utf-8'))
    official=json.loads((ROOT/'sources/per_bait/官方完整道具价值摘录.json').read_text('utf-8'))
    ledger=json.loads((ROOT/'sources/per_bait/整活动价值复核.json').read_text('utf-8'))
    unit={i:float(v['gems'])/500 for i,v in official.items() if isinstance(v.get('gems'),(int,float))}
    unit.update({i:v['gems']/500 for i,v in ledger['valuations'].items() if v['gems'] is not None})
    # User 20:38: unused bait terminal value is R2100 one diamond; consumed fish no recovery; coin->1exp.
    bait=1/500;coin_ret=unit['1008'];coin_ref=unit['19003']*4/125
    rw=x3('Reward__Reward');fishes={f['id']:f for f in M['fish']}
    drops=x3('ActvFishingGameDrop__ActvFishingGameDrop')
    rules=x3('ActvFishingGameOrderRule__ActvFishingGameOrderRule')
    orderweights={int(r['OrderQuality']):int(r['RandomWeight']) for r in rules if r['RuleKind']=='ORDER_QUALITY_WEIGHT'}
    qw={q:w/sum(orderweights.values()) for q,w in orderweights.items()}
    refR={q:next(x['expected_coin'] for x in M['orders'] if x['quality']==q and x['matches']==3) for q in qw}
    target=[]
    for lev in [x for x in M['pool_model'] if x['farm']==21760001]:
        ds=[x for x in drops if int(x['PoolID'])==lev['pool']];total=sum(int(x['Weight']) for x in ds)
        p={int(x['FishID']):int(x['Weight'])/total for x in ds};ids=sorted(p)
        nq=collections.Counter(fishes[i]['quality'] for i in ids)
        patterns={};target_points={}
        for q in qw:
            rule=next(x for x in rules if x['RuleKind']=='FISH_QUALITY_WEIGHT' and int(x['OrderQuality'])==q)
            weights={f:int(rule['FishQuality'+str(f)+'Weight']) for f in nq};den=sum(weights.values())
            g={i:weights[fishes[i]['quality']]/den/nq[fishes[i]['quality']] for i in ids}
            target_points[q]=3*sum(g[i]*fishes[i]['point'] for i in ids)
            pats=collections.Counter()
            for triple in itertools.combinations_with_replacement(ids,3):
                counts=collections.Counter(triple);mass=6/math.prod(math.factorial(n) for n in counts.values())
                mass*=math.prod(g[i]**n for i,n in counts.items())
                pat=tuple(sorted((round(p[i],15),n) for i,n in counts.items()))
                pats[pat]+=mass
            assert abs(sum(pats.values())-1)<1e-10
            patterns[q]=pats
        for batch in [1,5,10,50]:
            times={q:sum(w*completion(pat,batch)*batch for pat,w in pats.items()) for q,pats in patterns.items()}
            mergeT=sum(qw[q]*sum(w*completion(pat,batch,True)*batch for pat,w in pats.items()) for q,pats in patterns.items())
            T=sum(qw[q]*times[q] for q in qw);R=sum(qw[q]*refR[q] for q in qw)
            anyhitT=sum(qw[q]*sum(w*3/sum(p for p,n in pat) for pat,w in pats.items()) for q,pats in patterns.items())
            target.append({'level':lev['level'],'batch':batch,'mean_baits_per_round':T,'mean_actions_per_round':T/batch,
                           'by_order_quality':times,'merged_duplicate_sensitivity_baits':mergeT,
                           'any_target_three_hits_sensitivity_baits_x1':anyhitT,
                           'reference_round_coin':R,'reference_round_usd':R*coin_ref,
                           'target_coin_per_bait':R/T,'target_usd_per_bait_reference':R/T*coin_ref,
                           'all_fish_base_point_reference':lev['point_per_bait'],
                           'target_fish_point_per_round':sum(qw[q]*target_points[q] for q in qw),
                           'ordinary_sale_coin_per_bait':lev['point_per_bait']-sum(qw[q]*target_points[q] for q in qw)/T,
                           'base_coin_per_bait':lev['point_per_bait']-sum(qw[q]*target_points[q] for q in qw)/T,
                           'total_coin_per_bait':lev['point_per_bait']+(R-sum(qw[q]*target_points[q] for q in qw))/T,
                           'total_usd_per_bait_reference':(lev['point_per_bait']+(R-sum(qw[q]*target_points[q] for q in qw))/T)*coin_ref,
                           'below_unused_bait_recovery':(lev['point_per_bait']+(R-sum(qw[q]*target_points[q] for q in qw))/T)*coin_ref<bait})
    def item_value(i):
        if i=='9201070':return bait
        return unit.get(i)
    def valued(goods):
        return {'known_usd':sum(n*item_value(i) for i,n in goods.items() if item_value(i) is not None),
                'unpriced':{i:n for i,n in goods.items() if item_value(i) is None}}
    # Finite current fishing shop. End balance is 1 adventure exp per coin, not old speed recovery.
    wallet=np.arange(100001,dtype=float)*coin_ret
    for z in B['fish_shop']:
        if z['known_unit_gems'] is None:continue
        value=z['known_unit_gems']/500*z['x3_quantity'];cost=z['x3_price'];left=z['x3_limit'];power=1
        while left:
            n=min(power,left);left-=n;power*=2;c=n*cost
            if c<len(wallet):wallet[c:]=np.maximum(wallet[c:],wallet[:-c]+n*value)
    def W(c):
        i=int(c);assert i+1<len(wallet)
        return float(wallet[i]*(1-c+i)+wallet[i+1]*(c-i))
    bp=[]
    for z in x3('ActvBattlePassScore__BattlePassScoreReward'):
        if z['Group']!='9204':continue
        fr=rewards([r for r in rw if r['RewardID']==z['FreeReward']]);pa=rewards([r for r in rw if r['RewardID']==z['SuperReward']])
        bp.append({'level':int(z['Level']),'xp':int(z['Count']),'free':fr,'paid':pa,
                   'free_value_unused_bait':valued(fr),'paid_value_unused_bait':valued(pa)})
    pig=next(p for p in M['packs'] if p['id']==4903076)
    pig={**pig,'unlock_fish':20,'direct_known_usd_excluding_bait':sum(n*unit[i] for i,n in pig['contents'].items() if i in ['1002','2022']),
         'unused_50bait_usd':50*bait}
    rank=[]
    for z in x3('Rank__RankRewardSlotCfg'):
        if z['RankType'] not in ['2086','2087']:continue
        goods=rewards([r for r in rw if r['RewardID']==z['RewardID']]);coins=goods.pop('9201077',0)
        rank.append({'scope':'总榜' if z['RankType']=='2086' else '单日日榜','begin':int(z['RankSlotBegin']),'end':int(z['RankSlotEnd']),
                     'items':goods,'fish_coin':coins,**valued(goods),'coin_exchange_increment_at_zero':W(coins) if coins else 0,
                     'coin_retirement_only_usd':coins*coin_ret})
    ao=next(x for x in x3('ActvOnline__ActvOnline') if x['ID']=='100652')
    white=set(ao['RechargePointPackWhitelist'].replace(',','|').split('|'))
    cum=[];keys=0;keyval=B['one_entry_comparison'][0]['known_total_usd']
    for z in x3('ActvTask__ActvTask'):
        if z['ContentID']!=ao['ContentID']:continue
        goods=rewards([x for x in rw if x['RewardID']==z['Reward']]);keys+=goods['1242']
        cum.append({'task':z['ID'],'points':int(z['Count']),'keys_this':goods['1242'],'keys_cumulative':keys,
                    'known_usd_reference':keys*keyval})
    cum.sort(key=lambda x:x['points'])
    scenarios=[]
    for label,cost,baits,buybp,buypig,points in [('免费满BP',0,64,False,False,0),('购买BP满级',9.99,339,True,False,100),
        ('BP+存钱罐',12.98,389,True,True,130),('BP+罐+$99.99补给',112.97,889,True,True,1130)]:
        # Pool-by-level renewal-rate approximation requested by user, not an exact transient simulation.
        coins=0
        levels=[x for x in M['pool_model'] if x['farm']==21760001]
        for i,lev in enumerate(levels):
            end=levels[i+1]['threshold'] if i+1<len(levels) else baits
            n=max(0,min(baits,end)-lev['threshold'])
            coins+=n*next(x['total_coin_per_bait'] for x in target if x['level']==lev['level'] and x['batch']==1)
        kval=max([x['keys_cumulative'] for x in cum if x['points']<=points],default=0)
        direct=16+(pig['direct_known_usd_excluding_bait'] if buypig else 0)+(300 if baits==889 else 0)
        scenarios.append({'label':label,'cash':cost,'baits':baits,'assumed_recharge_points':points,'mean_coin_budget':coins,
             'coin_exchange_at_mean_budget_usd':W(coins),'other_direct_known_usd':direct,'cumulative_keys':kval,'cumulative_known_usd_reference':kval*keyval,
             'total_known_usd_reference':W(coins)+direct+kval*keyval,'paid_assistance_cards':5 if buybp else 0,
             'all_bait_unused_recovery_usd':baits*bait})
    out={'status':'DRAFT_USER_RULES_20261106_NOT_DEPLOYED','unit':'USD','rules':{'unused_bait_diamonds':1,'unused_bait_usd':bait,'fish_recovery_usd':0,
        'coin_recovery_item':'1008','coin_recovery_count':1,'coin_recovery_usd':coin_ret,'material_reference_coin_usd':coin_ref},
        'target_reference':{'quality_probability':qw,'full_round_coin_by_quality':refR,'mean_round_coin':sum(qw[q]*refR[q] for q in qw),
          'reward_split_reference':{q:{'first':15*2**(q-1),'second':15*2**(q-1),'third_mean':refR[q]-30*2**(q-1),'round_total':refR[q]} for q in qw},
          'ordinary_sale_trial':'Ordinary or already-completed-target duplicate fish sell at current fish Point; target progress fish do NOT also sell. Price decoupled from order quality; trial not finalized.',
          'status':'P2 full-match total round prize is a comparison assumption; NOT final new hit+complete reward config.',
          'counts':'P2 three independent draws may repeat. Main model requires each target slot; duplicate-merged sensitivity separately shown.',
          'batch':'same fish contributes at most once per batch; at most one completed round per batch; no spillover reuse. Fixed-level long-run approximation.'},
        'target':target,'piggy':pig,'bp':bp,'rank':rank,'cumulative':{'activity':100652,'content':629,'fish_pack_currently_eligible':any(str(x['id']) in white for x in M['packs']),
          'tiers':cum,'key_known_usd_reference':keyval,'design_instruction':'User accepts existing black-Friday cumulative reward. Add fishing packs to whitelist; not currently effective.'},
        'rod_trial':[{'label':'免费','price':0,'batch':1,'manual_cap':1,'hit_area':.30,'coin_multiplier':1.,'weight_floor':0}, {'label':'4.99档','price':4.99,'batch':5,'manual_cap':5,'hit_area':.35,'coin_multiplier':1.2,'weight_floor':.03}, {'label':'19.99档','price':19.99,'batch':10,'manual_cap':10,'hit_area':.45,'coin_multiplier':1.6,'weight_floor':.09}, {'label':'49.99档/全购','price':49.99,'batch':50,'manual_cap':10,'hit_area':.60,'coin_multiplier':2.,'weight_floor':.15}], 'rod_trial_status':'用户允许恢复币/分/重量加成及判定区；具体幅度按P2同单档价位作试算，未写配置。币和累计分同源只乘一次。',
        'scenarios':scenarios,'notes':['7-day full-BP scenario assumes other daily tasks completed; free50bait+10hour speeds, paid275bait+5assistance cards.',
          'No fish salvage. Used bait and unused-bait retirement mutually exclusive. Returned bait not valued twice.',
          'Scenarios use renewal rate by level and optimal finite exchange at mean coins, not E[f(C)] or exact crossing-level simulation.',
          'Cumulative rewards require whitelist inclusion in future config; no game files changed. Keys use existing unit reference, not full box stage EV.',
          'Rank is conditional per placement, not everyone wins; daily-rank coin value is incremental W(C+reward)-W(C), not fixed coin rate.']}
    save(ROOT/'evidence/x3_design_v2.json',out)
    print('v2 rules',out['rules'])
    print('single batches',[(x['level'],round(x['mean_baits_per_round'],3),round(x['total_usd_per_bait_reference'],6)) for x in target if x['batch']==1])
    return out

if __name__=='__main__':calculate()
