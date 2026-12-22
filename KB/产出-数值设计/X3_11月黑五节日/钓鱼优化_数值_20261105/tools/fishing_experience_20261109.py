"""先体验后定数：逐日领取、逐批开钓；50/50整数建议仅用于比较，不覆盖正式奖励。"""
from pathlib import Path
import json,hashlib,html,csv
import numpy as np
from numba import njit
from exchange_cost_20261109 import draw_targets,table
from target_rewards import reward_record

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'收口_20261109/钓鱼体验曲线_1721'
# Proposal, not approved configuration. Odd 135 keeps one-coin rounding difference visible.
FIRST=np.array([11,22,45],np.int64)
LAST=np.array([12,23,45],np.int64)
COMPLETE=np.array([34,68,135],np.int64)
STATS=['cash_cents','fish','coin','ordinary','base','completion','rounds','actions','rounds_started',
       'wait1_sum','wait2_sum','wait3_sum','hit1_count','hit2_count','hit3_count','rebate_bait',
       'paid_bait','stock','first_wait1','first_wait2','first_wait3','shadow_ordinary','bp_level']
DAILY=['fish','actions','cash_cents','login_bait','free_bp_bait','rebate_bait','paid_bait',
       'ordinary','base','completion','rounds','stock','coin','shadow_ordinary']
TRACE=['day','action','fish_before','fish_after','level','batch','rod','new_targets','round_complete',
       'ordinary','base','completion','coin_cumulative','shadow_cumulative','round_number','round_grade',
       'cash_cents','first_new_order','last_new_order','bait_after']


def inputs():
    m=json.loads((ROOT/'evidence/model.json').read_text(encoding='utf-8'))
    old=json.loads((ROOT/'evidence/x3_design_v2.json').read_text(encoding='utf-8'))
    cost=json.loads((ROOT/'收口_20261109/兑换美元成本/兑换美元成本_模型.json').read_text(encoding='utf-8'))
    fish=sorted([f for f in m['fish'] if f['farm']==21760001],key=lambda f:f['id'])
    index={f['id']:i for i,f in enumerate(fish)}
    levels=[z for z in m['pool_model'] if z['farm']==21760001]
    prob=np.zeros((8,32));drops=table('ActvFishingGameDrop__ActvFishingGameDrop')
    for j,lev in enumerate(levels):
        rows=[z for z in drops if int(z['PoolID'])==lev['pool']]
        total=sum(int(z['Weight']) for z in rows)
        for z in rows:prob[j,index[int(z['FishID'])]]=int(z['Weight'])/total
    cdf=np.cumsum(prob,axis=1);cdf[:,-1]=1.
    cat=cost['catalog'];arr=lambda k:np.array([z[k] for z in cat],np.int64)
    ach=json.loads((ROOT/'纪念卡与英雄皮肤_20261106/设计数据.json').read_text(encoding='utf-8'))
    paidbait=np.array([int(z['paid'].get('9201070',0)) for z in old['bp']],np.int64)
    paidaid=np.array([int(z['paid'].get('9201071',0)) for z in old['bp']],np.int64)
    freebait=np.array([int(z['free'].get('9201070',0)) for z in old['bp']],np.int64)
    args=(np.array([z['threshold'] for z in levels],np.int64),prob,cdf,
          np.array([f['point'] for f in fish],np.int64),np.array([f['quality'] for f in fish],np.int64),
          np.array([f['bait'] for f in fish],np.int64),np.array([[50,30,20,0],[30,30,30,10],[10,30,40,20]],np.int64),
          arr('cents'),arr('bait'),arr('assist'),arr('limit'),np.array([z['successful_fish'] for z in ach['packs']],np.int64),
          freebait,paidbait,paidaid)
    return m,levels,fish,cost,args


@njit(cache=True)
def run(n,seed,policy,pace,thresholds,prob,cdf,points,quality,rebates,qweights,
        costs,baits,aids,limits,gates,bpfree,bppaid,bpaid,trace_player=-1,budget_cents=9993,purchase_quota=None,milestones=None):
    stats=np.zeros((n,23));days=np.zeros((n,7,14));trace=np.zeros((20000,20));nt=0
    for player in range(n):
        np.random.seed(seed+player*1009)
        stock=0;aid=0;cash=0;caught=0;rod=0;xp=0;freelevel=0;paidlevel=0
        purchased=np.zeros(len(costs),np.int64);seen=np.zeros(32,np.bool_)
        oq,wanted=draw_targets(0,quality,prob,qweights);mask=0;round_start=0;round_actions=0;round_no=1
        stats[player,8]=1;stats[player,18:21]=-1
        for day in range(7):
            startcash=cash;startcaught=caught;stock+=2;xp+=290;dailycaught=0;taskmask=0
            days[player,day,3]=2
            cap=budget_cents if pace==0 else budget_cents*(day+1)//7
            if day==0 and policy[4]:
                if policy[0]==3 and cash+costs[3]<=cap and (purchase_quota is None or purchase_quota[3]>0):
                    purchased[3]=1;cash+=costs[3];stock+=baits[3];aid+=aids[3];rod=3
                    days[player,day,6]+=baits[3]
                else:
                    want=3 if policy[0]==4 else policy[0]
                    for k in range(want):
                        if cash+costs[k]>cap:break
                        if purchase_quota is not None and purchased[k]>=purchase_quota[k]:break
                        purchased[k]=1;cash+=costs[k];stock+=baits[k];aid+=aids[k];rod=k+1
                        days[player,day,6]+=baits[k]
            while True:
                lev=min(20,xp//100)
                while freelevel<lev:
                    stock+=bpfree[freelevel];days[player,day,4]+=bpfree[freelevel];freelevel+=1
                if purchased[4]:
                    while paidlevel<lev:
                        stock+=bppaid[paidlevel];aid+=bpaid[paidlevel];days[player,day,6]+=bppaid[paidlevel];paidlevel+=1
                if stock<=0:
                    buy=-1
                    if policy[0]==3 and rod==0:buy=3
                    elif policy[0] in (1,2,4):
                        want=3 if policy[0]==4 else policy[0]
                        if rod<want:buy=rod
                    if buy>=0 and cash+costs[buy]>cap:buy=-1
                    if buy>=0 and purchase_quota is not None and purchased[buy]>=purchase_quota[buy]:buy=-1
                    if buy<0:
                        best=1e30
                        for k in range(4,len(costs)):
                            if purchased[k]>=limits[k] or cash+costs[k]>cap:continue
                            if purchase_quota is not None and purchased[k]>=purchase_quota[k]:continue
                            if k==5 and caught<20:continue
                            if 6<=k<12:
                                j=k-6
                                if caught<gates[j] or (j>0 and not purchased[k-1]):continue
                            score=costs[k]/max(1,baits[k]) if policy[2] in (0,2) else costs[k]
                            if policy[2] in (2,3):
                                if k==4:score=-3
                                elif k==5:score=-2
                            tie=False
                            if buy>=0 and score==best:
                                if policy[2]==0:tie=aids[k]>aids[buy]
                                elif policy[2]==2:tie=baits[k]>baits[buy] or (baits[k]==baits[buy] and aids[k]>aids[buy])
                            if score<best or tie:best=score;buy=k
                    if buy<0:break
                    purchased[buy]+=1;cash+=costs[buy]
                    if buy<=3:
                        rod=3 if buy==3 else buy+1
                    if buy!=4:
                        stock+=baits[buy];aid+=aids[buy];days[player,day,6]+=baits[buy]
                    # BP is claimed per achieved level, including already earned levels, not 275 bait on purchase.
                    continue
                level=0
                for j in range(8):
                    if caught>=thresholds[j]:level=j
                batch=1
                if policy[1]:batch=1 if rod==0 else 5 if rod==1 else 10 if rod==2 else 50
                batch=min(batch,stock);forced=-1
                if aid>0:
                    minp=2.
                    if policy[3]:
                        for j in range(3):
                            f=wanted[j]
                            if not(mask&(1<<j)) and 0<prob[level,f]<minp:minp=prob[level,f];forced=f
                    if forced<0:
                        for f in range(32):
                            if not seen[f] and 0<prob[level,f]<minp:minp=prob[level,f];forced=f
                if forced>=0:aid-=1
                allpoint=0;ordinary=0;newmask=mask;new=0;rebate=0;gain=0
                hitbefore=0
                for j in range(3):
                    if mask&(1<<j):hitbefore+=1
                for j in range(batch):
                    u=np.random.random();f=0
                    while f<31 and cdf[level,f]<=u:f+=1
                    if j==0 and forced>=0:f=forced
                    allpoint+=points[f];ordinary+=points[f]
                    if not seen[f]:seen[f]=True;rebate+=rebates[f]
                    for t in range(3):
                        if wanted[t]==f and not(newmask&(1<<t)):
                            newmask|=1<<t;new+=1;ordinary-=points[f]
                            gain+=LAST[oq] if newmask==7 else FIRST[oq]
                done=newmask==7
                complete=COMPLETE[oq] if done else 0
                mult=10000 if rod==0 else 12000 if rod==1 else 16000 if rod==2 else 20000
                paid=(ordinary+gain+complete)*mult//10000
                opart=ordinary*mult//10000;cpart=complete*mult//10000;bpart=paid-opart-cpart
                shadow=allpoint*mult//10000
                end=caught+batch
                for j in range(hitbefore,hitbefore+new):
                    stats[player,9+j]+=end-round_start;stats[player,12+j]+=1
                    if round_no==1:stats[player,18+j]=end
                for k,value in [(2,paid),(3,opart),(4,bpart),(5,cpart),(7,1),(15,rebate),(21,shadow)]:stats[player,k]+=value
                for k,value in [(1,1),(5,rebate),(7,opart),(8,bpart),(9,cpart),(10,int(done)),(12,paid),(13,shadow)]:days[player,day,k]+=value
                if milestones is not None:
                    for g,goal in enumerate((320,800,2800,4960,6560,7760,9360)):
                        if milestones[player,g,0]<0 and stats[player,2]>=goal:
                            milestones[player,g,0]=cash;milestones[player,g,1]=end;milestones[player,g,2]=day+1
                stock=stock-batch+rebate;dailycaught+=batch
                for j in range(4):
                    gate=1 if j==0 else 5 if j==1 else 10 if j==2 else 20
                    if dailycaught>=gate and not(taskmask&(1<<j)):
                        taskmask|=1<<j;xp+=10 if j==0 else 50 if j==1 else 100 if j==2 else 200
                if player==trace_player:
                    trace[nt]=np.array([day+1,stats[player,7],caught,end,level+1,batch,rod,new,int(done),
                                       opart,bpart,cpart,stats[player,2],stats[player,21],round_no,oq+1,cash,
                                       hitbefore+1 if new else 0,hitbefore+new if new else 0,stock])
                    nt+=1
                caught=end
                if done:
                    stats[player,6]+=1;round_no+=1;stats[player,8]+=1;round_start=caught
                    oq,wanted=draw_targets(level,quality,prob,qweights);mask=0
                else:mask=newmask
                if caught>=15000:break
            days[player,day,0]=caught-startcaught;days[player,day,2]=cash-startcash;days[player,day,11]=stock
        stats[player,0]=cash;stats[player,1]=caught;stats[player,16]=days[player,:,6].sum()
        stats[player,17]=stock;stats[player,22]=freelevel
    return stats,days,trace[:nt],purchased


def normal_values(levels,prob,points):
    rows=[]
    for j,l in enumerate(levels):
        base=np.zeros(51)
        for f,p in enumerate(prob[j]):base[points[f]]+=p
        for name,b,mult in [('免费手动1条',1,10000),('×5竿/5条',5,12000),('×10竿/10条',10,16000),('最高竿/跳过动画50条',50,20000),('最高竿/手动1条',1,20000)]:
            dist=np.ones(1)
            for _ in range(b):dist=np.convolve(dist,base)
            ev=float(dist@((np.arange(len(dist))*mult)//10000))
            rows.append({'level':l['level'],'mode':name,'batch':b,'multiplier':mult/10000,'point_ev':float(prob[j]@points),
                         'coin_per_action':ev,'coin_per_fish':ev/b})
    return rows


def summarize(stats,days,budget_cents=9993):
    assert np.allclose(stats[:,2],stats[:,3]+stats[:,4]+stats[:,5])
    assert (stats[:,0]<=budget_cents).all() and (stats[:,17]>=0).all()
    assert np.allclose(days[:,:,12].sum(axis=1),stats[:,2])
    result={key:float(stats[:,i].mean()) for i,key in enumerate(STATS) if not key.startswith(('wait','hit','first_'))}
    result['players']=len(stats)
    result['daily']=[{key:float(days[:,day,i].mean()) for i,key in enumerate(DAILY)} for day in range(7)]
    result['waits']=[]
    for k in range(3):
        n=stats[:,12+k].sum()
        result['waits'].append({'order':k+1,'mean_fish_among_reached':float(stats[:,9+k].sum()/n),
                                'reached_rounds':int(n),'started_rounds':int(stats[:,8].sum()),
                                'reach_rate':float(n/stats[:,8].sum()),
                                'first_round_reach_rate':float((stats[:,18+k]>=0).mean()),
                                'first_round_mean':float(stats[stats[:,18+k]>=0,18+k].mean())})
    return result


def main():
    active=ROOT/'收口_20261109/ACTIVE_NUMERIC_POLICY.json'
    if active.exists() and json.loads(active.read_text(encoding='utf-8')).get('revision')=='BASIS_1846':
        from fishing_basis_paths_20261109 import main as build_current
        return build_current()
    OUT.mkdir(exist_ok=True)
    model,levels,fish,cost,args=inputs()
    screened=[]
    for i,p in enumerate(cost['policies']):
        raw=run(128,20261141,np.array(p,np.int64),0,*args)
        screened.append(float(raw[0][:,2].mean()))
        if i%24==0:print('screen experience',i,flush=True)
    winner=int(np.argmax(screened));policy=cost['policies'][winner]
    best=run(2048,20261151,np.array(policy,np.int64),0,*args)
    gs=[];gd=[];classes=[]
    for j,z in enumerate(cost['general_basis']['classes']):
        seed=20261161+j*100000
        raw=run(z['n'],seed,np.array(z['policy'],np.int64),1,*args)
        gs.append(raw[0]);gd.append(raw[1]);classes.append({'seed':seed,**z})
    general_stats=np.concatenate(gs);general_days=np.concatenate(gd)
    # Representative is ex-ante declared nearest median total coins, then lower sample index; no pretty-curve selection.
    def representative(s,d,classes_or_policy,is_general):
        idx=int(np.argmin(abs(s[:,2]-np.median(s[:,2]))));original=idx
        if is_general:
            for z in classes_or_policy:
                if idx<z['n']:break
                idx-=z['n']
            seed=z['seed']+idx*1009;p=z['policy'];pace=1
        else:seed=20261151+idx*1009;p=classes_or_policy;pace=0
        raw=run(1,seed,np.array(p,np.int64),pace,*args,trace_player=0)
        assert np.array_equal(raw[0][0],s[original]) and np.array_equal(raw[1][0],d[original])
        return {'sample_index':original,'seed':seed,'policy':p,'stats':dict(zip(STATS,map(float,raw[0][0]))),
                'batches':[dict(zip(TRACE,map(int,z))) for z in raw[2]],
                'purchases':[{'sku':cost['catalog'][i]['sku'],'name':cost['catalog'][i]['name'],'n':int(v)} for i,v in enumerate(raw[3]) if v]}
    rules={'first_two':FIRST.tolist(),'last_base':LAST.tolist(),'completion_extra':COMPLETE.tolist(),
           'base_total':(FIRST*2+LAST).tolist(),'round_total':(FIRST*2+LAST+COMPLETE).tolist(),
           'status':'EXPERIENCE_REVIEW_ONLY_FINAL_AMOUNTS_NOT_SET',
           'rounding':'135币史诗基础67、集齐68；49.63%/50.37%，差1币。此为保留预算建议，待体验评审后定。'}
    result={'version':'20261109_1721_experience_before_values','proposal':rules,'valuation':reward_record()['valuation'],
            'general':summarize(general_stats,general_days),'optimal':summarize(best[0],best[1]),
            'normal':normal_values(levels,args[1],args[3]),'levels':levels,
            'optimal_policy':policy,'optimal_policy_id':winner,'general_classes':classes,
            'screening':{'policies':len(screened),'samples_each':128,'seed':20261141,'validation_samples':2048,'validation_seed':20261151,'objective':'maximise period total fish coins'},
            'representatives':{'general':representative(general_stats,general_days,classes,True),'optimal':representative(best[0],best[1],policy,False)},
            'conditions':['100%成功；7天每天其他任务290XP，钓鱼任务1/5/10/20各给10/50/100/200XP，每项每天一次。',
                '每天登录2饵；BP每100XP升1级，免费/付费按已到等级领取，付费后补领此前级别；不在D1预领64或275饵。首次新鱼返饵钓到才领。',
                '一般由P2两期2997人期最终竿档权重迁移；总预算上限99.93美元，每日累计支出上限floor(9993×天数/7)美分，仅为匀速预算脚本，非实测日订单。',
                '优化允许D1前置买竿，选择102条策略中总币最多者；同总预算99.93，实际现金单列，不限制操作时长。',
                '两条路线都在当日做完其他任务后，把可得鱼饵用完；没有秒/分钟耗时数据，不推算真实在线时长。',
                '目标跨天保留、池与等级按批开始锁定、同种每批一次、批内最多一轮；目标刷新沿冻结代码采用本批开始等级。',
                '等待均值分首轮及所有已到达轮；未到达者右删失，报告到达率，不能把已完成轮均值当无限供饵的无条件等待。',
                '普通对照为同一批实际鱼全部按Point卖出的反事实；目标实际路线扣除每种推进目标1条的普通价，余鱼正常卖，避免双领。',
                '50/50仅建议用于体验，不覆盖17:18现役数值或其历史兑换成本，不表示已获最终定数。'],
            'source':{'model_sha256':hashlib.sha256((ROOT/'evidence/model.json').read_bytes()).hexdigest(),
                      'cost_model_sha256':hashlib.sha256((ROOT/'收口_20261109/兑换美元成本/兑换美元成本_模型.json').read_bytes()).hexdigest()}}
    (OUT/'体验模型.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    for name,z in result['representatives'].items():
        with (OUT/(name+'_逐批.csv')).open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=TRACE);w.writeheader();w.writerows(z['batches'])
    print(json.dumps({k:{x:result[k][x] for x in ['cash_cents','fish','rounds','coin','base','completion','shadow_ordinary','waits']} for k in ['general','optimal']},ensure_ascii=False))


if __name__=='__main__':main()
