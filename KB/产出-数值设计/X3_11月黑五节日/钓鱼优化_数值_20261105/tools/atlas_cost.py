"""在每条收集轨迹上按礼包整包/限购算美元预算；不把奖励估值抵现金。"""
from pathlib import Path
import collections,csv,io,json,subprocess
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'单渔场图鉴阶段投放_20261106'
N=5000;SEED=20261106;CAP=10000;FREE=64
INF=10**9

def calculate():
    source=json.loads((OUT/'阶段迁移数据.json').read_text('utf-8'));ref=source['ref']
    def read(name):
        raw=subprocess.check_output(['git','-C',r'C:\x3-project','show',ref+':gdconfig/tsv/'+name+'.tsv'])
        rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'))
        return [dict(zip(rows[5],r)) for r in rows[6:] if r and r[0]]
    fish=sorted([f for f in read('ActvFishingGameFish__ActvFishingGameFish') if f['FarmID']=='21760001'],key=lambda f:int(f['ID']))
    index={f['ID']:i for i,f in enumerate(fish)}
    levels=sorted([l for l in read('ActvFishingGameLevel__ActvFishingGameLevel') if l['FarmID']=='21760001'],key=lambda l:int(l['ExpThreshold']))
    drops=read('ActvFishingGameDrop__ActvFishingGameDrop')
    thresholds=np.array([int(l['ExpThreshold']) for l in levels]);cdfs=[];pool_ids=[];rare_order=[]
    for l in levels:
        rows=[r for r in drops if r['PoolID']==l['DropPoolID']]
        weights=np.array([int(r['Weight']) for r in rows]);ids=np.array([index[r['FishID']] for r in rows],dtype=np.uint32)
        cdfs.append(np.cumsum(weights)/sum(weights));pool_ids.append(ids)
        rare_order.append(ids[np.argsort(weights,kind='stable')])
    bait=np.array([int(f['ActivationBaitCount']) for f in fish],dtype=np.int32)
    goals=[r['target_unique_fish'] for r in source['proposed_stages']]
    eligible=[int(thresholds[next(i for i,ids in enumerate(pool_ids) if len(ids)>=g)]) for g in goals]
    design=json.loads((ROOT/'纪念卡与英雄皮肤_20261106/设计数据.json').read_text('utf-8'))
    ach=design['packs'];gates=np.array([r['successful_fish'] for r in ach]);gifts=np.array([r['bait'] for r in ach])
    acash=np.r_[0,np.cumsum([round(r['usd']*100) for r in ach])]
    # Achievement list is treated as a purchase chain: each prefix includes all earlier packs.
    plans=[(k,b,p) for k in range(7) for b in range(2) for p in range(2)]
    fixedcash=np.array([acash[k]+999*b+299*p for k,b,p in plans],dtype=np.int32)
    def fixed_bait_before(t):
        available=np.r_[0,np.cumsum(gifts*(gates<t))]
        return np.array([available[k]+275*b+50*p*int(t>20) for k,b,p in plans],dtype=np.int32)
    rng=np.random.default_rng(SEED);uniforms=[]
    def randoms(t):
        while len(uniforms)<t:uniforms.append(rng.random(N))
        return uniforms[t-1]
    def natural(t):
        level=int(np.searchsorted(thresholds,t-1,side='right')-1)
        return pool_ids[level][np.searchsorted(cdfs[level],randoms(t),side='right')].copy(),level
    # Three assistance policies, sharing the same random-number stream.
    # 0: none; 5/10: wait for enough species to unlock, then fill rare missing species.
    times=np.zeros((3,len(goals),N),dtype=np.int32)
    peaks=np.zeros((3,len(goals),len(plans),N),dtype=np.int32)
    rebates=np.zeros_like(times)
    state=np.zeros(N,dtype=np.uint32);count=np.zeros(N,dtype=np.int16);returned=np.zeros(N,dtype=np.int32)
    peak=np.zeros((len(plans),N),dtype=np.int32);snapshots={0:(state.copy(),count.copy(),returned.copy(),peak.copy())}
    for t in range(1,CAP+1):
        peak=np.maximum(peak,t-returned[None,:]-FREE-fixed_bait_before(t)[:,None])
        draw,level=natural(t);bit=np.left_shift(np.uint32(1),draw);new=(state&bit)==0
        state|=bit;count+=new;returned+=new*bait[draw]
        for g,need in enumerate(goals):
            hit=(times[0,g]==0)&(count>=need)
            times[0,g,hit]=t;peaks[0,g,:,hit]=peak[:,hit].T;rebates[0,g,hit]=returned[hit]
        if t in eligible:snapshots[t]=(state.copy(),count.copy(),returned.copy(),peak.copy())
        if np.all(times[0,-1]):break
    assert np.all(times[0]),'baseline censored'
    print('cost baseline trajectories complete',t,flush=True)
    for a,quota in [(1,5),(2,10)]:
        for g,need in enumerate(goals):
            start=eligible[g];state,count,returned,peak=[x.copy() for x in snapshots[start]]
            left=np.full(N,quota,dtype=np.int16);active=np.ones(N,dtype=bool)
            for t in range(start+1,CAP+1):
                debit=t-returned[None,:]-FREE-fixed_bait_before(t)[:,None]
                peak[:,active]=np.maximum(peak[:,active],debit[:,active])
                draw,level=natural(t);forced=active&(left>0);chosen=np.zeros(N,dtype=bool)
                if np.any(forced):
                    for f in rare_order[level]:
                        hit=forced&~chosen&((state&np.left_shift(np.uint32(1),f))==0)
                        draw[hit]=f;chosen|=hit
                    left[chosen]-=1
                bit=np.left_shift(np.uint32(1),draw);new=((state&bit)==0)&active
                state[active]|=bit[active];count+=new;returned+=new*bait[draw]
                done=active&(count>=need)
                times[a,g,done]=t;peaks[a,g,:,done]=peak[:,done].T;rebates[a,g,done]=returned[done]
                active[done]=False
                if not np.any(active):break
            assert not np.any(active),'assistance trajectories censored'
        print('assistance policy complete',quota,flush=True)
    # Exact bounded whole-pack covering cost by bait and assistance tier (0/5/10+).
    packs={r['ID']:r for r in read('Pack__Pack')};price={r['Id']:int(r['Dollar']) for r in read('Pack__PackPrice')}
    rewards=read('Reward__Reward')
    def goods(rid):
        result=collections.Counter()
        for r in rewards:
            if r['RewardID']==rid:
                assert r['DropType']=='1' and (not r['MaxNum'] or r['MaxNum']==r['MinNum'])
                result[r['ItemID']]+=int(r['MinNum'])
        return result
    supplement=[]
    for pid in map(str,range(4903077,4903085)):
        p=packs[pid];items=goods(p['Content']);assert not p['Prepack']
        supplement.append({'pack_id':int(pid),'bait':items['9201070'],'assist':items['9201071'],
                           'cents':price[p['Price']],'limit':int(p['BuyCount']),'timecycle':p['TimeCycleID']})
    maximum=sum(p['bait']*p['limit'] for p in supplement)
    dp=np.full((3,maximum+1),INF,dtype=np.int32);dp[0,0]=0
    for p in supplement:
        left=p['limit'];power=1
        while left:
            n=min(left,power);left-=n;power*=2;old=dp.copy();q=p['bait']*n;extra=p['assist']//5*n
            for tier in range(3):
                dest=min(2,tier+extra)
                dp[dest,q:]=np.minimum(dp[dest,q:],old[tier,:-q]+p['cents']*n)
    cover=np.minimum.accumulate(dp[:,::-1],axis=1)[:,::-1]
    best=np.full((len(goals),N),INF,dtype=np.int32);baseline=best.copy();best_time=np.full_like(best,CAP)
    best_plan=np.zeros_like(best);best_rebate=np.zeros_like(best);best_assist=np.zeros_like(best)
    best_need=np.zeros_like(best);noaid_time=times[0]
    for g,need in enumerate(goals):
        for j,(k,b,p) in enumerate(plans):
            lastgate=int(gates[k-1]) if k else 0
            for tier in range(3):
                for a in range(min(2,b+tier)+1):
                    required=peaks[a,g,j];assert required.max()<=maximum
                    c=fixedcash[j]+cover[tier,required]
                    allowed=(times[a,g]>=lastgate)&((times[a,g]>=20)|(not p))
                    c=np.where(allowed,c,INF)
                    update=(c<best[g])|((c==best[g])&(times[a,g]<best_time[g]))
                    best[g,update]=c[update];best_time[g,update]=times[a,g,update]
                    best_plan[g,update]=j*3+tier;best_rebate[g,update]=rebates[a,g,update]
                    best_assist[g,update]=a*5;best_need[g,update]=required[update]
                # Same prices, but every assistance card is deliberately left unused.
                q=peaks[0,g,j];z=fixedcash[j]+cover[tier,q]
                z=np.where((noaid_time[g]>=lastgate)&((noaid_time[g]>=20)|(not p)),z,INF)
                baseline[g]=np.minimum(baseline[g],z)
    assert np.all(best<INF) and np.all(baseline<INF)
    assert np.all(best<=baseline),'zero-assist policy must remain a valid option'
    # All natural-path stage counts must reproduce the earlier table exactly.
    for i,stage in enumerate(source['proposed_stages']):
        assert abs(float(np.mean(times[0,i]))-stage['mean_successful_catches'])<1e-9
    stats=[]
    def usd_stats(x):return {'mean':float(np.mean(x)/100),'p50':float(np.quantile(x,.5)/100),'p90':float(np.quantile(x,.9)/100)}
    for g,need in enumerate(goals):
        counter=collections.Counter(map(int,best_plan[g]));common=[]
        for code,n in counter.most_common(4):
            j,tier=divmod(code,3);k,b,p=plans[j]
            common.append({'fraction':n/N,'achievement_prefix':k,'paid_bp':bool(b),'piggy':bool(p),'supplement_assist_tier':tier*5})
        stats.append({'unique_fish':need,'cash_budget_usd':usd_stats(best[g]),'cash_if_no_assistance_usd':usd_stats(baseline[g]),
                      'mean_baits_consumed_under_selected_route':float(np.mean(best_time[g])),
                      'mean_first_rebate_received':float(np.mean(best_rebate[g])),
                      'mean_required_external_baits_before_bp_pig_achievement':float(np.mean(peaks[0,g,0])),
                      'mean_supplement_shortfall_after_selected_fixed_packs':float(np.mean(best_need[g])),
                      'most_common_portfolios':common})
    result={'ref':ref,'players':N,'seed':SEED,'stages':stats,'supplement_skus':supplement,
            'free_baits':{'days':7,'daily_login':14,'full_free_bp':50,'total':FREE,'conditional':'7日其他BP任务全做满级；期末预算，不是首日可领64'},
            'paid_bp':{'price_usd':9.99,'bait':275,'assist':5,'limit':1},
            'piggy':{'price_usd':2.99,'bait':50,'unlock_catches':20,'limit':1},
            'achievement_proposal':ach,'assistance_policies':[0,5,10],
            'interpretation':'每条模拟轨迹按候选购包组合取最低可覆盖现金预算，再求均值/分位；是事后预算前沿，不是玩家盲买策略的真实消费预测，也不宣称全游戏全渠道最低成本。',
            'assumptions':['逐条钓、100%成功、不额外购买鱼竿；每条含定向鱼仍扣1饵','定向卡等到可解锁足够鱼种后，优先补未见的最稀有鱼，最多使用10张','返饵在钓到新鱼后才到帐；成就赠饵在其成功条数门槛后才可用','成就按前缀顺序购买，使用本案六档方案；旧8档不再计入','礼包按显式BuyCount预算，不额外假定日刷新次数；8个补给SKU全部按当前固定内容','不扣钻石/VIP/累充/榜奖等附赠价值，也不把已用饵按$0.4回收再加一次','购包组合可预知本条轨迹终点，是设计预算参考；未包含实际支付行为、真实成功率和自动批次锁池']}
    (OUT/'预期成本数据.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    np.savez_compressed(OUT/'成本轨迹样本.npz',cash_cents=best,no_assist_cash_cents=baseline,selected_consumed=best_time,
                        baseline_consumed=times[0],baseline_peak_external=peaks[0,:,0],selected_rebates=best_rebate,
                        selected_plan=best_plan,selected_assist=best_assist,selected_supplement_need=best_need)
    print(json.dumps({'costs':[(r['unique_fish'],r['cash_budget_usd']) for r in stats]},ensure_ascii=False),flush=True)
    return result

def markdown_section(data,stages):
    out=['## 每档预期成本（美元预算参考）','',
         '**主表是理想化购包预算**：对5000条模拟轨迹分别配可覆盖的低价整包组合，再求期望/中位/P90。它可以预知各轨迹终点，属于偏理想的设计预算，不是玩家盲买的真实平均消费，也不宣称全渠道全策略最低。',
         '', '**条件**：7天其他BP任务每日做满、登录14饵＋免费BP50饵到手；逐条钓、100%成功，不另外买竿。付费BP、罐、成就与补给的现金全部计入。包内最多使用10张定向辅助，在足够鱼种解锁后补缺。',
         '', '|收集种数|累计图鉴卡|预算期望USD|中位预算USD|P90预算USD|','|---|---|---|---|---|']
    for s,c in zip(stages,data['stages']):
        assert s['target_unique_fish']==c['unique_fish']
        v=c['cash_budget_usd'];out.append(f"|{c['unique_fish']}|{s['cumulative'].get('NEW_FISH_CARD',0)}|${v['mean']:.2f}|${v['p50']:.2f}|${v['p90']:.2f}|")
    out+=['', '这些金额已经包含所选BP/罐/成就包，不能再把$9.99或$2.99加一次。前几档$0表示在上述7日免费条件下可覆盖，不是首日零投入必达。',
          '', '### 不用定向辅助的对照','',
          '|收集种数|使用包内辅助：预算期望|同货架但不用辅助：预算期望|差额|','|---|---|---|---|']
    for c in data['stages']:
        if c['unique_fish'] not in [16,24,28,30,32]:continue
        a=c['cash_budget_usd']['mean'];b=c['cash_if_no_assistance_usd']['mean']
        out.append(f"|{c['unique_fish']}|${a:.2f}|${b:.2f}|${b-a:.2f}|")
    out+=['', '原阶段表的239/1771等钓鱼条数是不使用辅助的基准；不能把这些次数与主表使用辅助后的现金混成同一路径。主表32种所选路线平均消耗约'+f"{data['stages'][-1]['mean_baits_consumed_under_selected_route']:.1f}"+'饵。',
          '', '### 32种中位预算的一条可核购包组合：$159.91','',
          '- 六档成就先买前五档：$86.95，获得489饵，并取得3张额外成就卡；没有提前使用1320条门槛后才给的第六档563饵。',
          '- 付费BP：$9.99，275饵＋5定向辅助；免费轨50饵已经包含在免费64中。',
          '- 存钱罐：$2.99，钓满20条解锁后给50饵。',
          '- 补给：250饵包$49.99＋50饵包$9.99，共300饵。',
          '- 现金合计$159.91；免费64＋首集196＋付费1114＝1374饵。这只是中位附近的一条可覆盖路线，不能保证每个随机结果都够，P90为$164.90。',
          '', '30种与32种预算接近：两档都要先跨过1320经验的8级解锁门槛；购包按整包、包内定向补缺，后两种往往无需再买新包。不是把两个收集档错误合并。',
          '', '### 计价与时序','',
          '- 首集返饵按实际出现逐笔到账，最后两种首次返的饵不能提前用；净外购需求取全路径累计缺口峰值，不是简单总耗饵减196。',
          '- 成就只用本案六档草案10/28/55/113/283/563饵、$1.99/4.99/9.99/19.99/49.99/99.99，并按前缀购买、在20/70/170/320/820/1320条后才能领赠饵；旧8档不再加一套。',
          '- 当前补给用4903077～4903084的PackPrice实际美元及BuyCount：25/$4.99、50/$9.99、100/$19.99、250/$49.99、500/$99.99；重复SKU各自算限购，500饵补给一档限10。未擅自增加日刷新次数。',
          '- 补给自带的5/10定向辅助与BP5张一起计可用数量；一张替换下一批首鱼，本表逐条钓故仍每次消耗1饵。按已解锁鱼中未收集、最稀有优先补；不是把50条全变目标鱼。',
          '- 这是达到图鉴阶段的购饵预算，所选成就包还会发额外卡；不是把纪念卡升满20张的全部成本。',
          '- 钻石、VIP、累充、排行榜及材料价值都是奖励，不抵扣真实美元付款；未用饵$0.4回收估值也不拿来充当买饵单价。',
          '- 若7天任务不满、首返已领过、实际命中率下降，或改批量锁池/礼包赠品，需重算；本表不含完成其他BP任务的额外资源/现金。',
          '', '算法与逐轨迹结果：tools/atlas_cost.py、预期成本数据.json、成本轨迹样本.npz；主模型与原无辅助轨迹共用随机流，原12档次数独立核对一致。','']
    return out

if __name__=='__main__':calculate()
