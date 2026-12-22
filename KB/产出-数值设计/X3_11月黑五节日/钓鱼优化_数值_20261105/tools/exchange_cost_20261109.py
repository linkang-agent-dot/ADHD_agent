"""鱼币兑换成本：比较可执行购包策略与P2竿档加权的一般路线。

只读冻结配置、当前候选金额，不修改游戏配置或原整期路径结果。
策略仅在已知当前库存/进度下购买，未看未来随机结果；达到兑换目标立即停止。
"""
from pathlib import Path
import collections,hashlib,json,math,sys
import numpy as np
from numba import njit
from closeout_20261109 import table,REF
from target_rewards import HIT_REWARDS,COMPLETE_REWARDS,reward_record

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'收口_20261109/兑换美元成本'

@njit(cache=True)
def draw_targets(level,quality,prob,qweights):
    u=np.random.random()*160
    oq=0 if u<100 else 1 if u<150 else 2
    chosen=np.full(3,-1,np.int64)
    for slot in range(3):
        counts=np.zeros(4,np.int64)
        for f in range(32):
            if prob[level,f]<=0:continue
            used=False
            for j in range(slot):
                if chosen[j]==f:used=True
            if not used:counts[quality[f]-1]+=1
        total=0
        for q in range(4):
            if counts[q]>0:total+=qweights[oq,q]
        x=np.random.random()*total;qchosen=0
        for q in range(4):
            if counts[q]>0:
                x-=qweights[oq,q]
                if x<0:qchosen=q;break
        pick=int(np.random.random()*counts[qchosen])
        for f in range(32):
            if prob[level,f]<=0 or quality[f]!=qchosen+1:continue
            used=False
            for j in range(slot):
                if chosen[j]==f:used=True
            if not used:
                if pick==0:chosen[slot]=f;break
                pick-=1
    return oq,chosen

@njit(cache=True)
def simulate(n,seed,policy,thresholds,prob,cdf,points,quality,rebates,qweights,
             cost,baits,assist,limits,gates,amounts,kinds,stagegoals,stagecards,
             cash_cap=-1,period_stats=None):
    # policy: rod intention 0/1/2/3(all-buy)/4(sequential highest), bulk, order, assist priority, upfront.
    countgoals=len(amounts);nitems=len(cost)
    hitcost=np.full((n,countgoals),-1,np.int64)
    hitcounts=np.zeros((n,countgoals,nitems),np.int16)
    hitcatches=np.zeros((n,countgoals),np.int32)
    hitcoins=np.zeros((n,countgoals),np.int64)
    freecoins=np.zeros(n,np.int64)
    for player in range(n):
        np.random.seed(seed+player*1009)
        stock=64;aid=0;cash=0;caught=0;coin=0;rod=0;owned=0
        rounds=0;target_paid=0;ordinary_paid=0;completed_target_paid=0;round_bank=0;hit_paid=0;completion_paid=0
        seen=np.zeros(32,np.bool_);purchased=np.zeros(nitems,np.int16)
        oq,wanted=draw_targets(0,quality,prob,qweights);hitmask=0
        if policy[4]:
            if policy[0]==3:
                if cash_cap<0 or cost[3]<=cash_cap:
                    purchased[3]=1;stock+=baits[3];aid+=assist[3];cash+=cost[3];rod=3
            else:
                target=3 if policy[0]==4 else policy[0]
                for k in range(target):
                    if cash_cap>=0 and cash+cost[k]>cash_cap:break
                    purchased[k]=1;stock+=baits[k];aid+=assist[k];cash+=cost[k];rod=k+1
        free_recorded=False
        while True:
            # Independent goals use the same wallet from zero; no simultaneous spending across rows.
            graphcards=0;species=0
            for f in range(32):
                if seen[f]:species+=1
            for j in range(len(stagegoals)):
                if species>=stagegoals[j]:graphcards+=stagecards[j]
            for g in range(countgoals):
                if hitcost[player,g]>=0:continue
                need=amounts[g];eligible=True
                if kinds[g]>0:
                    missing=max(0,20-owned-graphcards)
                    if missing>10:eligible=False
                    need=min(3,missing)*320+max(0,missing-3)*800
                    if kinds[g]==2:need+=2800
                if eligible and coin>=need:
                    hitcost[player,g]=cash;hitcatches[player,g]=caught;hitcoins[player,g]=coin
                    for k in range(nitems):hitcounts[player,g,k]=purchased[k]
            if stock<=0:
                if not free_recorded:
                    freecoins[player]=coin;free_recorded=True
                buy=-1
                # Rod purchases are intentional policy choices, never selected with future knowledge.
                if policy[0]==3 and rod==0:buy=3
                elif policy[0] in (1,2,4):
                    want=3 if policy[0]==4 else policy[0]
                    if rod<want:buy=rod
                if buy>=0 and cash_cap>=0 and cash+cost[buy]>cash_cap:buy=-1
                if buy<0:
                    best=1e30
                    for k in range(4,nitems):
                        if purchased[k]>=limits[k]:continue
                        if cash_cap>=0 and cash+cost[k]>cash_cap:continue
                        if k==5 and caught<20:continue
                        if 6<=k<12:
                            j=k-6
                            if caught<gates[j] or (j>0 and purchased[k-1]==0):continue
                        if policy[2]==0:score=cost[k]/max(1,baits[k])
                        elif policy[2]==1:score=cost[k]
                        elif policy[2]==2:
                            score=cost[k]/max(1,baits[k])
                            if k==4:score=-3
                            elif k==5:score=-2
                        else:
                            score=cost[k]
                            if k==4:score=-3
                            elif k==5:score=-2
                        # Ascending-price routes keep their declared achievement-before-supply tie order.
                        tie_better=False
                        if score==best and buy>=0:
                            if policy[2]==0:tie_better=assist[k]>assist[buy]
                            elif policy[2]==2:tie_better=baits[k]>baits[buy] or (baits[k]==baits[buy] and assist[k]>assist[buy])
                        if score<best or tie_better:
                            best=score;buy=k
                if buy<0:break
                purchased[buy]+=1;cash+=cost[buy];stock+=baits[buy];aid+=assist[buy]
                if buy<=2:rod=buy+1
                elif buy==3:rod=3
                elif 6<=buy<12:
                    j=buy-6
                    if j==3:owned+=1
                    elif j==4:owned+=2
                    elif j==5:owned+=3
            level=0
            for j in range(8):
                if thresholds[j]<=caught:level=j
            batch=1
            if policy[1]:batch=1 if rod==0 else 5 if rod==1 else 10 if rod==2 else 50
            batch=min(batch,stock)
            forced=-1
            if aid>0:
                minp=2.
                if policy[3]:
                    for j in range(3):
                        f=wanted[j]
                        if not (hitmask&(1<<j)) and prob[level,f]>0 and prob[level,f]<minp:
                            minp=prob[level,f];forced=f
                if forced<0:
                    for f in range(32):
                        if not seen[f] and 0<prob[level,f]<minp:minp=prob[level,f];forced=f
            if forced>=0:aid-=1
            ordinary=0;gain=0;newmask=hitmask;newbait=0
            for j in range(batch):
                u=np.random.random();f=0
                while f<31 and cdf[level,f]<=u:f+=1
                if j==0 and forced>=0:f=forced
                ordinary+=points[f]
                if not seen[f]:seen[f]=True;newbait+=rebates[f]
                for t in range(3):
                    if wanted[t]==f and not(newmask&(1<<t)):
                        newmask|=1<<t;ordinary-=points[f]
                        gain+=HIT_REWARDS[oq]
            hit_gain=gain
            if newmask==7 and hitmask!=7:gain+=COMPLETE_REWARDS[oq]
            mult=10000 if rod==0 else 12000 if rod==1 else 16000 if rod==2 else 20000
            paid=(ordinary+gain)*mult//10000
            ordinary_part=ordinary*mult//10000
            target_part=paid-ordinary_part
            completion_part=(gain-hit_gain)*mult//10000
            completion_paid+=completion_part;hit_paid+=target_part-completion_part
            ordinary_paid+=ordinary_part;target_paid+=target_part;round_bank+=target_part
            coin+=paid
            if newmask==7:
                rounds+=1;completed_target_paid+=round_bank;round_bank=0
                oq,wanted=draw_targets(level,quality,prob,qweights);hitmask=0
            else:hitmask=newmask
            stock-=batch;stock+=newbait;caught+=batch
            if caught>20000:break
        if not free_recorded:freecoins[player]=coin
        if period_stats is not None:
            period_stats[player,0]=cash;period_stats[player,1]=caught;period_stats[player,2]=coin
            period_stats[player,3]=rounds;period_stats[player,4]=target_paid;period_stats[player,5]=ordinary_paid
            period_stats[player,6]=completed_target_paid;period_stats[player,7]=round_bank
            if period_stats.shape[1]>=10:
                period_stats[player,8]=hit_paid;period_stats[player,9]=completion_paid
    return hitcost,hitcounts,hitcatches,hitcoins,freecoins

def summary(result,g,catalog):
    cash,counts,catches,coins,_=result;ok=cash[:,g]>=0
    result={'reach_rate':float(ok.mean()),'mean_cash_usd':None,'p50_cash_usd':None,'p90_cash_usd':None,'mean_mc_se_usd':None,'portfolios':[]}
    if not ok.any():return result
    c=cash[ok,g]/100
    result.update(mean_cash_usd=float(c.mean()),p50_cash_usd=float(np.quantile(c,.5)),p90_cash_usd=float(np.quantile(c,.9)),
        mean_mc_se_usd=float(c.std(ddof=1)/math.sqrt(len(c))) if len(c)>1 else 0,
        free_rate=float((cash[:,g]==0).mean()),mean_catches=float(catches[ok,g].mean()),mean_wallet=float(coins[ok,g].mean()))
    patterns=collections.Counter(tuple(map(int,x)) for x in counts[ok,g])
    for pattern,n in patterns.most_common(3):
        purchases=[{'sku':catalog[k]['sku'],'name':catalog[k]['name'],'count':v,'cash_usd':catalog[k]['cents']*v/100} for k,v in enumerate(pattern) if v]
        result['portfolios'].append({'fraction_of_reached':n/int(ok.sum()),'cash_usd':sum(x['cash_usd'] for x in purchases),'purchases':purchases})
    return result

def main():
    active=ROOT/'收口_20261109/ACTIVE_NUMERIC_POLICY.json'
    if active.exists() and json.loads(active.read_text(encoding='utf-8')).get('revision')=='BASIS_1846':
        from fishing_basis_paths_20261109 import main as build_current
        return build_current()
    OUT.mkdir(exist_ok=True)
    m=json.loads((ROOT/'evidence/model.json').read_text(encoding='utf-8'))
    design=json.loads((ROOT/'纪念卡与英雄皮肤_20261106/设计数据.json').read_text(encoding='utf-8'))
    stage=json.loads((ROOT/'单渔场图鉴阶段投放_20261106/图鉴阶段_当前调整.json').read_text(encoding='utf-8'))
    fish=sorted([f for f in m['fish'] if f['farm']==21760001],key=lambda f:f['id'])
    idx={f['id']:i for i,f in enumerate(fish)}
    points=np.array([f['point'] for f in fish],np.int64);quality=np.array([f['quality'] for f in fish],np.int64)
    rebates=np.array([f['bait'] for f in fish],np.int64)
    levels=[r for r in m['pool_model'] if r['farm']==21760001]
    thresholds=np.array([l['threshold'] for l in levels],np.int64)
    prob=np.zeros((8,32));drops=table('ActvFishingGameDrop__ActvFishingGameDrop')
    for l,lev in enumerate(levels):
        rows=[r for r in drops if int(r['PoolID'])==lev['pool']];total=sum(int(r['Weight']) for r in rows)
        for r in rows:prob[l,idx[int(r['FishID'])]]=int(r['Weight'])/total
    cdf=np.cumsum(prob,axis=1);cdf[:,-1]=1
    qweights=np.array([[50,30,20,0],[30,30,30,10],[10,30,40,20]],np.int64)
    catalog=[]
    def add(sku,name,cents,bait,aid,limit=1):catalog.append(dict(sku=sku,name=name,cents=cents,bait=bait,assist=aid,limit=limit))
    add('4903086','×5竿',499,5,0);add('4903087','×10竿升级',1999,20,2);add('4903088','最高竿升级',4999,60,6)
    add('4903089','一键全购鱼竿',4999,85,8);add('4903085','付费BP',999,275,5);add('4903076','存钱罐',299,50,0)
    for i,z in enumerate(design['packs']):add('NEW_ACH_'+str(i+1),'成就第'+str(i+1)+'档',round(z['usd']*100),z['bait'],0)
    for z in m['packs']:
        if 4903077<=z['id']<=4903084:add(str(z['id']),f"{z['price']:.2f}美元补给",round(z['price']*100),int(z['bait']),int(z['contents'].get('9201071',0)),z['limit'])
    cost=np.array([c['cents'] for c in catalog],np.int64);baits=np.array([c['bait'] for c in catalog],np.int64)
    assist=np.array([c['assist'] for c in catalog],np.int64);limits=np.array([c['limit'] for c in catalog],np.int64)
    gates=np.array([z['successful_fish'] for z in design['packs']],np.int64)
    targets=sorted(set([int(z['x3_price']) for z in m['exchange']]+[320,640,800,960,1760,2560,2800,3360,4160,4960,5760,6560,7760,9360]))
    amounts=np.array(targets+[0,0],np.int64);kinds=np.array([0]*len(targets)+[1,2],np.int64)
    stagegoals=np.array([s['target_unique_fish'] for s in stage['active_stages']],np.int64)
    stagecards=np.array([s['target_goods'].get('NEW_FISH_CARD',0) for s in stage['active_stages']],np.int64)
    args=(thresholds,prob,cdf,points,quality,rebates,qweights,cost,baits,assist,limits,gates,amounts,kinds,stagegoals,stagecards)
    policies=[]
    for rod in range(5):
        for bulk in ([0] if rod==0 else [0,1]):
            for order in [0,1,2]:
                for aid in [0,1]:
                    for upfront in ([0] if rod==0 else [0,1]):policies.append((rod,bulk,order,aid,upfront))
    train=[]
    for i,policy in enumerate(policies):
        raw=simulate(384,20261109,np.array(policy,np.int64),*args)
        stats=[]
        for g in range(len(amounts)):
            reached=raw[0][:,g]>=0
            stats.append(float(raw[0][:,g].mean())/100 if reached.all() else float('inf'))
        train.append(stats)
        if i%24==0:print('screen',i,'/',len(policies),flush=True)
    trained=np.array(train)
    winners=np.argmin(trained,axis=0);selected=sorted(set(map(int,winners)))
    validated={}
    for p in selected:
        raw=simulate(2048,20261119,np.array(policies[p],np.int64),*args)
        validated[p]=[summary(raw,g,catalog) for g in range(len(amounts))]
        print('validated',p,policies[p],flush=True)
    # General proxy uses actual final-rod distribution among paid fishing participants in P2.
    rodrows=json.loads((ROOT/'evidence/reused_rod.json').read_text(encoding='utf-8'))['data']
    historical=collections.Counter()
    for z in rodrows:historical[int(z['rod'])]+=int(z['payers'])
    group=[historical[1],historical[2]+historical[3],historical[4]+historical[5],historical[6]]
    samples=np.array(group,dtype=float)/sum(group);general=[];general_raw=[]
    for j,rod in enumerate([0,1,2,4]):
        # Sequential rod tiers; BP then pig, remaining available packs by price ascending; bulk fishing.
        policy=(rod,1,3,0,0)
        raw=simulate(int(group[j]),20261129+j*100000,np.array(policy,np.int64),*args)
        general_raw.append(raw);general.append({'weight':samples[j],'policy':policy,'n':group[j]})
    combined=tuple(np.concatenate([raw[k] for raw in general_raw],axis=0) for k in range(5))
    rows=[]
    for g,amount in enumerate(amounts):
        p=int(winners[g]);best=validated[p][g]
        training_reachable=math.isfinite(trained[p,g])
        if not training_reachable:best=dict(best,status='not_fully_reachable_in_candidate_samples')
        else:best=dict(best,status='candidate_strategy_minimum_expected_cost')
        rows.append({'goal_kind':int(kinds[g]),'coin_target':int(amount) if not kinds[g] else None,
            'goal':'鱼币'+str(amount) if not kinds[g] else '满级20张纪念卡'+('＋互动道具' if kinds[g]==2 else ''),
            'optimal':best,'optimal_policy_id':p,'optimal_policy':policies[p],
            'general':summary(combined,g,catalog)})
    record={'status':'CONDITIONAL_ON_UNCONFIRMED_TARGET_AMOUNTS','ref':REF,'catalog':catalog,
        'source_original_model_sha256':hashlib.sha256((ROOT/'evidence/model.json').read_bytes()).hexdigest(),
        'source_current_scenario_sha256':hashlib.sha256((ROOT/'收口_20261109/整期路径_试算.json').read_bytes()).hexdigest(),
        'target_amounts':reward_record(),
        'screening':{'policies':len(policies),'samples_each':384,'seed':20261109},
        'validation':{'selected_policy_ids':selected,'samples_each':2048,'seed':20261119},
        'policies':[list(p) for p in policies],
        'policy_key':['rod_intention:0none/1x5/2x10/3allbuy/4sequential_highest','bulk:0single/1max','buy_order:0bait_per_USD/1cash_ascending/2value_large_tie/3BP_pig_then_ascending','assist:0collection/1current_target','rod_upfront'],
        'general_basis':{'P2_paid_participants':sum(group),'P2_original_rod_counts':dict(historical),'mapped_weights':samples.tolist(),'classes':general,
            'source':'reused_rod.json: 春节1417＋深海1580名钓鱼付费参与者；按最终最高竿档payers聚合，非实际订单序列'},
        'assumptions':['期末7天非钓鱼BP任务做满、登录14＋免费BP50饵；不是D1可领64。图鉴首次返饵钓到后立即领取，最多196；仅首次。',
            '成就礼包是付费，不列免费；达成功鱼数且购买前序档后才可买。图鉴卡/付费成就卡抵扣满级缺卡数，不抵现金。',
            '17:18已定单条基础反馈、集齐大奖：按轮档2/5/10命中＋62/120/240完成额外，整轮68/135/270守恒；新目标不重复卖；鱼竿倍率统一一次；100%成功。',
            '每个兑换目标独立从零开始，未花币给别的商品；各行成本不能相加代表同一玩家。合购与满级目标另算共享钱包。',
            '最优为102条预定义合法可执行策略中，384样本比较均值后选策略，再用独立2048样本估计成本；不是全局理论最优或逐轨迹事后挑最低。',
            '策略到库存耗尽才按规则买包，达到代币目标立即停；最高竿可手动1条，省钱路线可选择单条；未限制操作时间。',
            '一般为P2最终竿档分布迁移情景：不买竿/×5/×10/逐档最高，其他先BP、罐，再可解锁成就与补给按现金从低到高；不是P2真实订单序列或X3行为预测。',
            '礼包限购按当前整期BuyCount，不按每日重复；全部TimeCycleID=0。未知活动日刷新、榜奖、现有库存及累充换来的其他币不额外加入。',
            '金额为整包总现金，不用附赠钻石/VIP等估值抵付款；期望/P50/P90不是保证价。样本未完全达到的目标不报确定成本。',
            '2800鱼币为新皮肤互动道具；英雄皮肤本体只最高竿/全购，单独现金渠道为49.99美元全购。'],
        'rows':rows}
    (OUT/'兑换美元成本_模型.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
    np.savez_compressed(OUT/'策略筛选_均值现金.npz',mean_cost=trained,amounts=amounts,kinds=kinds)
    for row in rows:
        if row['coin_target'] in [320,800,2800,4960,6560,7760,9360,100000] or row['goal_kind']:
            print(row['goal'],row['optimal']['mean_cash_usd'],row['general']['mean_cash_usd'],row['optimal']['reach_rate'],row['general']['reach_rate'],flush=True)

if __name__=='__main__':main()
