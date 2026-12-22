"""单鱼饵收益：共同官方价本、互斥回收/兑换、失败敏感性，仅读证据。"""
import csv,json,math,collections,hashlib
from pathlib import Path
import numpy as np
from research import ROOT,save
from calculate import x3,p2,J,rewards

GPU=500
S=ROOT/'sources/per_bait'
def tbl(n):
    rows=list(csv.reader((S/(n+'.tsv')).open(encoding='utf-8-sig'),delimiter='\t'))
    return [{k:v for k,v in zip(rows[5],r) if k} for r in rows[6:] if r and r[0].isdigit()]

def main():
    model=json.loads((ROOT/'evidence/model.json').read_text(encoding='utf-8'))
    ledger=json.loads((S/'整活动价值复核.json').read_text(encoding='utf-8'))
    official=json.loads((S/'官方完整道具价值摘录.json').read_text(encoding='utf-8'))
    unit={i:float(r['gems']) for i,r in official.items() if isinstance(r.get('gems'),(float,int))}
    unit.update({i:r['gems'] for i,r in ledger['valuations'].items() if r['gems'] is not None})
    minute=unit['11001'];coin=3*minute
    items={r['ID']:r for r in x3('Item__Item')}
    assert all(items['9201007'][k]==items['11024'][k] for k in ['Type','SubType','UseType','UseEffect'])
    assert items['9201007']['UseParameter']=='900' and items['11024']['UseParameter']=='3600'
    fish_value=unit['11024']*900/3600
    # Same physical 1-minute and 15-minute training speeds, valued on the X3 common price book.
    retake=p2(2137)
    assert json.loads(next(r for r in retake if r['A_INT_id']=='21371367')['A_MAP_give_asset'])=={'typ':'item','id':11111101,'val':3}
    rw=x3('Reward__Reward');xret=x3('ActvFishingGameRetake__ActvFishingGameRetake')
    rr=next(r for r in xret if r['ItemID']=='9201077')
    assert rewards([r for r in rw if r['RewardID']==rr['RewardIDs']])=={'11001':3.0}
    # Primitive shop value. Unknown objects are excluded from the known-value policy, never assigned zero.
    missing=set()
    def value_item(i,seen=()):
        if i in unit:return unit[i]
        if i in seen:raise ValueError('cycle '+i)
        if i in items and items[i]['UseEffect']=='2' and items[i]['UseParameter'].isdigit():
            rows=[r for r in rw if r['RewardID']==items[i]['UseParameter']]
            if rows and all(r['DropType']=='1' and r['DropPara']=='10000' for r in rows):
                vs=[value_item(r['ItemID'],seen+(i,)) for r in rows]
                if all(v is not None for v in vs):return sum(v*float(r['MinNum']) for r,v in zip(rows,vs))
        missing.add(i);return None
    fish_shop=[]
    for e in model['exchange']:
        val=value_item(e['x3_item'])
        fish_shop.append({**e,'known_unit_gems':val,'gems_per_coin':None if val is None else val*e['x3_quantity']/e['x3_price']})
    known=[x for x in fish_shop if x['gems_per_coin'] is not None]
    assert max(x['gems_per_coin'] for x in known)<coin
    # Because every known offer is inferior to retirement recovery, the known optimum is exact and linear.
    levels=[]
    fish_by_id={r['id']:r for r in model['fish']}
    drops=x3('ActvFishingGameDrop__ActvFishingGameDrop')
    for l in model['pool_model']:
        if l['farm']!=21760001:continue
        p=l['quality_probability'];fresh=sum(p[str(q)]*next(f['bait'] for f in model['fish'] if f['quality']==q) for q in range(1,5))
        levels.append({**l,'fish_terminal_gems':fish_value,'coin_terminal_gems':coin*l['point_per_bait'],
                       'known_loop_gems':fish_value+coin*l['point_per_bait'],
                       'known_loop_usd':(fish_value+coin*l['point_per_bait'])/GPU,
                       'first_fish_activation_bait_if_unseen':fresh,'activation_bait_recovery_gems':fresh*minute})
    # First activation is once per distinct fish, not once per duplicate in a batch.
    new_rods=[('无付费竿',1,False),('×5',5,False),('×10',10,False),('自动上限50',50,True)]
    rod_rows=[];failure=[]
    def success(h,k):
        if h==.5:return .5
        if h==1:return 1.0
        return 1/(1+((1-h)/h)**k)
    for lev in [levels[0],levels[-1]]:
        candidates=[r for r in drops if int(r['PoolID'])==lev['pool']];w=sum(int(r['Weight']) for r in candidates)
        probs={int(r['FishID']):int(r['Weight'])/w for r in candidates}
        for label,n,automatic in new_rods:
            fresh_bait=sum((1-(1-p)**n)*fish_by_id[i]['bait'] for i,p in probs.items())/n
            rod_rows.append({'level':lev['level'],'rod':label,'batch':n,'automatic':automatic,'hit_area':.3,
                'coin_bonus':0,'weight_floor_bonus':0,'per_bait_fish':1,'per_bait_coin':lev['point_per_bait'],
                'per_batch_coin':n*lev['point_per_bait'],'per_bait_known_gems':lev['known_loop_gems'],
                'new_unseen_activation_bait_per_bait':fresh_bait,'unseen_activation_terminal_gems_per_bait':fresh_bait*minute})
            for hit in [.3,.5,.7,.9]:
                # Highest quality in the batch controls difficulty. This covariance must not be discarded.
                F=0.;A=0.;win=0.;point_win=0.
                for q in range(1,5):
                    pq=lev['quality_probability'][str(q)];point=next(f['point'] for f in model['fish'] if f['quality']==q)
                    prevF,prevA=F,A;F+=pq;A+=pq*point
                    mass=F**n-prevF**n
                    point_mass=A*F**(n-1)-prevA*prevF**(n-1)
                    s=1 if automatic else success(hit,q+1)
                    win+=mass*s;point_win+=point_mass*s
                failure.append({'level':lev['level'],'rod':label,'batch':n,'per_click_hit_assumption':hit,
                    'batch_success_probability':win,'coin_per_attempted_bait_if_failure_costs':point_win,
                    'known_gems_per_attempted_bait_if_failure_costs':fish_value*win+coin*point_win,
                    'automatic':automatic})
    # P2 old rod parameters are not X3 x5/x10 equivalents. No x5 rod existed in the source.
    p2_rods=[]
    for r in J('per_bait_rod'):
        p2_rods.append({**r,'coin_per_bait':r['trade_coin']/r['bait'],
                       'coin_recovery_equivalent_gems_per_bait':r['trade_coin']/r['bait']*coin})
    p2_totals=[]
    for p in ['春节','深海']:
        a=[r for r in p2_rods if r['p']==p];bait=sum(r['bait'] for r in a);cc=sum(r['trade_coin'] for r in a)
        use=[r for r in J('per_bait_fish_use') if r['p']==p]
        produced=next(r['qty'] for r in use if r['reason_id']=='fishing_drop' and r['change_type']=='1')
        submitted=next(r['qty'] for r in use if r['reason_id']=='fishing_trade' and r['change_type']=='2')
        recycled=next(r['qty'] for r in use if r['reason_id']=='item_recycle' and r['change_type']=='2')
        assert produced==bait and 0<=recycled<=produced-submitted
        p2_totals.append({'period':p,'bait':bait,'trade_coin':cc,'coin_per_bait':cc/bait,
            'coin_recovery_equivalent_gems_per_bait':cc/bait*coin,
            'fish_produced':produced,'fish_submitted':submitted,'fish_recycled_in_window':recycled,
            'non_submitted_fish':produced-submitted,
            'residual_fish_terminal_gems_per_bait':(produced-submitted)/bait*fish_value,
            'known_hold_coin_and_residual_fish_route_gems_per_bait':(cc*coin+(produced-submitted)*fish_value)/bait,
            'actual_fish_recycle_common_equivalent_gems_per_bait':recycled/bait*fish_value,
            'already_exchanged_common_material_gems_per_bait':sum(r['common_material_x3_equivalent_gems'] for r in a)/bait})
    # Old order policy brackets: each order spends exactly3 fish, and those same fish cannot also retire.
    qprob={1:100/160,2:50/160,3:10/160};old_policy=[]
    for matches in [0,2,3]:
        e=sum(qprob[q]*next(o['expected_coin'] for o in model['orders'] if o['quality']==q and o['matches']==matches) for q in [1,2,3])/3
        for rod in model['rods']:
            factor=rod['coin_per_order_factor']
            old_policy.append({'matches':matches,'rod_level':int(rod['Level']),'coin_per_fish':e*factor,'coin_route_gems_per_fish':e*factor*coin})
    # Source pack costs are gross cash per unit, not an intrinsic valuation of the bait itself.
    costs=[]
    for pack in model['packs']:
        pid=pack['id'];tpl=str(pid-4903063+2013450053)
        if pack['bait']:
            b=pack['bait'];package=sum(q*unit[i] for i,q in pack['contents'].items() if i!='9201070' and i in ['1002','2022'])
            costs.append({'game':'X3','period':'固定旧配置','pack':pid,'bait':b,'usd':pack['price'],'bait_per_usd':b/pack['price'],
                'gross_usd_per_bait':pack['price']/b,'gross_gems_per_bait':pack['price']/b*GPU,
                'direct_package_known_gems':package,'limit':pack['limit'],
                'pure_loop_roi_L1':b*levels[0]['known_loop_gems']/(pack['price']*GPU),
                'pure_loop_roi_L8':b*levels[-1]['known_loop_gems']/(pack['price']*GPU),
                'package_plus_loop_roi_L8':(b*levels[-1]['known_loop_gems']+package)/(pack['price']*GPU)})
        for p in ['春节','深海']:
            flow=[r for r in J('flow') if r['p']==p and r['asset_id']=='11112833' and r['change_type']=='1' and r['reason_id'] in ['iap_pack','inner_iap_pack'] and r['reason_sub_id'].split('_')[0]==tpl]
            if not flow:continue
            events=sum(r['events'] for r in flow);b=sum(r['qty'] for r in flow)/events
            sr=next(r for r in J('reused_sku') if r['p']==p and r['r']=='ALL' and r['tpl']==tpl);price=sr['rev']/sr['n']
            history=next(r for r in p2_totals if r['period']==p)
            costs.append({'game':'P2','period':p,'pack':tpl,'bait':b,'usd':price,'bait_per_usd':b/price,
                'gross_usd_per_bait':price/b,'gross_gems_per_bait':price/b*GPU,'source_events':events,
                'coin_route_only_historical_ratio':history['coin_recovery_equivalent_gems_per_bait']/(price/b*GPU)})
    # One unit in box/slot, zero prior medals: exact bounded exchange function, same official values.
    rw_ref=collections.defaultdict(list)
    for r in tbl('Reward__Reward'):rw_ref[r['RewardID']].append(r)
    def reward_mean(rid):
        rows=rw_ref[str(rid)];out=collections.Counter();ws=sum(int(r['DropPara']) for r in rows if r['DropType']=='2')
        for r in rows:
            pr=int(r['DropPara'])/ws if r['DropType']=='2' else int(r['DropPara'])/10000
            qty=(int(r['MinNum'])+int(r.get('MaxNum') or r['MinNum']))/2
            if r['ItemType']=='1':out[r['ItemID']]+=qty*pr
            elif r['ItemType']=='3':out.update({i:v*qty*pr for i,v in reward_mean(r['ItemID']).items()})
        return out
    max_balance=1000;f=np.arange(max_balance+1,dtype=float)*minute
    for e in ledger['shop_valued']:
        left=e['limit'];power=1
        while left:
            q=min(power,left);left-=q;power*=2;c=e['price']*q;value=e['value']*q
            if c<=max_balance:f[c:]=np.maximum(f[c:],f[:-c]+value)
    craft=next(r for r in tbl('ActvCrafting__ActvCrafting') if r['ID']=='1521')
    pool=[r for r in tbl('ActvCrafting__ActvCraftingReward') if r['Group']==craft['RewardGroup']]
    w=sum(int(r['Weight']) for r in pool);boxcoins=collections.Counter();direct=collections.Counter()
    for r in pool:
        p=int(r['Weight'])/w;qty=int(r['ItemNum']);i=r['ItemID']
        if i=='1243':boxcoins[1+qty]+=p
        else:boxcoins[1]+=p;direct[i]+=p*qty
    boxdirect=sum(unit[i]*v for i,v in direct.items() if i in unit)
    assert abs(boxdirect-ledger['box_main_material_EV'])<1e-7
    slotpool=[r for r in tbl('ActvSlotMachineReward__ActvSlotMachineReward') if r['Group']=='103791']
    slotcoins=collections.Counter();slotdirect=collections.Counter();w=sum(int(r['Weight']) for r in slotpool)
    for r in slotpool:
        pr=int(r['Weight'])/w;goods=reward_mean(r['RewardID'])
        if goods.get('3791002'):slotcoins[int(goods['3791002'])]+=pr
        elif goods.get('3791003'):
            bp=np.zeros(21)
            for z in rw_ref['379701']:bp[int(z['MinNum'])]=int(z['DropPara'])/10000
            if int(goods['3791003'])==2:bp=np.convolve(bp,bp)
            for c,zp in enumerate(bp):slotcoins[c]+=pr*zp
        else:
            slotcoins[0]+=pr
            # 11-05 discussion correction swaps original4302 for11004; also show frozen original separately.
            slotdirect.update({('11004' if i=='4302' else i):v*pr for i,v in goods.items()})
    slotdirectgem=sum(unit[i]*v for i,v in slotdirect.items() if i in unit)
    assert abs(slotdirectgem-ledger['candidate_main_material_EV'])<1e-7
    boxret=sum(p*f[c] for c,p in boxcoins.items());slotret=sum(p*f[c] for c,p in slotcoins.items())
    comparison=[{'game':'X3福箱1521','basis':'1钥匙；零勋章起步，有限商店整数兑换/剩余回收','direct_gems':boxdirect,'exchange_gems':boxret,'known_total_gems':boxdirect+boxret,
        'currency_mean':sum(c*p for c,p in boxcoins.items()),'cost_usd_per_entry':99.99/400,'cost_pack':'130113',
        'coin_distribution':dict(boxcoins),'direct_physical':dict(direct)},
        {'game':'X3老虎机11-05修正参考','basis':'1币；4302→11004修正案，不是原冻结稿已生效声明','direct_gems':slotdirectgem,'exchange_gems':slotret,'known_total_gems':slotdirectgem+slotret,
        'currency_mean':sum(c*p for c,p in slotcoins.items()),'cost_usd_per_entry':99.99/500,'cost_pack':'参考稿99.99/500',
        'coin_distribution':dict(slotcoins),'direct_physical':dict(slotdirect)},
        {'game':'X3钓鱼改版基础L1','basis':'1饵成功结算、图鉴已激活、保留旧回收；目标奖励未定','direct_gems':fish_value,'exchange_gems':levels[0]['coin_terminal_gems'],'known_total_gems':levels[0]['known_loop_gems'],'cost_usd_per_entry':99.99/500,'cost_pack':'4903081'},
        {'game':'X3钓鱼改版基础L8','basis':'同上；等级8条件','direct_gems':fish_value,'exchange_gems':levels[-1]['coin_terminal_gems'],'known_total_gems':levels[-1]['known_loop_gems'],'cost_usd_per_entry':99.99/500,'cost_pack':'4903081'}]
    for r in comparison:
        r['known_total_usd']=r['known_total_gems']/GPU;r['pure_loop_return']=r['known_total_gems']/(r['cost_usd_per_entry']*GPU)
        r['cost_over_return']=1/r['pure_loop_return']
    out={'GPU':GPU,'valuation':'same official face-value and actual diamond supplements as latest box/slot frozen ledger; no mixed transaction UNIT',
        'unit_minute':minute,'unit_coin_recovery':coin,'fish_15min_training_value':fish_value,
        'fish_shop':fish_shop,'excluded_unpriced_items':sorted(missing),'all_known_shop_offers_worse_than_recovery':True,
        'level_EV':levels,'new_rod_EV':rod_rows,'failure_if_costs_scenarios':failure,'old_order_policy_brackets':old_policy,
        'P2_historical_by_rod':p2_rods,'P2_historical_aggregate':p2_totals,'pack_costs':costs,'one_entry_comparison':comparison,
        'success_fact':'X3 frozen preview and failure do not deduct bait; Claim/Auto deduct. P2 preview onlyCheckDec, ReceiveFishPreview/Auto doDec.',
        'unknowns':['new target hit/full-set reward numbers remain placeholders; not included','actual human per-click success not measured; scenarios are IID assumptions, not forecasts','P2 exclusive cosmetics/materials lack native verified value; no full native P2 utility claim','BP, level, piggy and rank are nonlinear gates; no independent per-fish monetary value','first atlas bait is a finite, conditional return; it cannot be both valued at recovery and replayed']}
    save(ROOT/'evidence/per_bait_value.json',out)
    print('coin',coin,'fish',fish_value,'X3 level EV',[(r['level'],r['known_loop_gems']) for r in levels])
    print('P2 totals',p2_totals)
    print('benchmarks',[{k:r[k] for k in ['game','direct_gems','exchange_gems','known_total_gems','pure_loop_return']} for r in comparison])

if __name__=='__main__':main()
