"""Daily-pack proposal uses immutable fishing basis; optional, unapproved puzzle kept separate."""
import numpy as np
from numba import njit
from fishing_experience_20261109 import draw_targets
FIRST=np.array([11,22,45],np.int64)
LAST=np.array([12,23,45],np.int64)
COMPLETE=np.array([34,68,135],np.int64)
HIT_CURRENT=np.array([20,40,80,160],np.int64)

@njit(cache=True)
def run_daily_plan(n,seed,policy,pace,thresholds,prob,cdf,points,quality,rebates,qweights,
        costs,baits,aids,limits,gates,bpfree,bppaid,bpaid,trace_player=-1,budget_cents=9993,purchase_quota=None,milestones=None,bp_mode=0,pack_coins=None,free_coins=None,graph_gates=None,graph_coins=None,goals=None,target_mode=1,confirmed_bonus=1,daily_limits=None,puzzle_enabled=1,release_days=None,daily_package_start=-1,final_daily_bait=125):
    daily_package_gift=np.zeros((n,7),np.int64)
    puzzle_daily=np.zeros((n,7,5),np.int64)
    wallets=np.zeros((n,7),np.int64);event_trace=np.zeros((30000,16+len(costs)));ne=0
    purchases=np.zeros((n,7,len(costs)),np.int64);bp_levels=np.zeros((n,7,2),np.int64);uniques=np.zeros((n,7),np.int64)
    stats=np.zeros((n,23));days=np.zeros((n,7,14));trace=np.zeros((20000,20));nt=0
    for player in range(n):
        np.random.seed(seed+player*1009)
        daily_final_claimed=False;daily_final_bait=0
        pmask=np.zeros(25,np.bool_);pr=np.zeros(5,np.bool_);pcols=np.zeros(5,np.bool_);pfull=False;pbait=0
        stock=0;aid=0;cash=0;caught=0;rod=0;xp=0;freelevel=0;paidlevel=0
        purchased=np.zeros(len(costs),np.int64);seen=np.zeros(32,np.bool_)
        oq,wanted=draw_targets(0,quality,prob,qweights);mask=0;round_start=0;round_actions=0;round_no=1
        stats[player,8]=1;stats[player,18:21]=-1
        for day in range(7):
            daily_bought=np.zeros(len(costs),np.int64)
            startcash=cash;startcaught=caught;stock+=2;xp+=290;dailycaught=0;taskmask=0
            days[player,day,3]=2
            cap=budget_cents if pace==0 else budget_cents*(day+1)//7
            if bp_mode==1 and not purchased[4] and cash+costs[4]<=cap and (purchase_quota is None or purchase_quota[4]>0):
                purchased[4]=1;cash+=costs[4]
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
                if daily_package_start>=0 and not daily_final_claimed:
                    all_five=True
                    for k in range(daily_package_start,daily_package_start+5):
                        if purchased[k]<1:all_five=False
                    if all_five:
                        daily_final_claimed=True;stock+=final_daily_bait;daily_final_bait+=final_daily_bait
                if puzzle_enabled:
                    # Five login cells, nineteen cumulative bait-spend cells, one >=$4.99 purchase.
                    qualifying=False
                    for k in range(len(costs)):
                        if purchased[k]>0 and costs[k]>=499:qualifying=True
                    threshold=np.array([5,10,15,20,25,30,40,50,60,70,80,90,100,120,150,200,250,300,400])
                    gained=0
                    for cell in range(25):
                        ready=(day+1>=cell+1) if cell<5 else (caught>=threshold[cell-5]) if cell<24 else qualifying
                        if ready and not pmask[cell]:pmask[cell]=True;gained+=1
                    for row in range(5):
                        if not pr[row] and pmask[row*5:row*5+5].all():pr[row]=True;gained+=1
                    for col in range(5):
                        ready=True
                        for row in range(5):
                            if not pmask[row*5+col]:ready=False
                        if ready and not pcols[col]:pcols[col]=True;gained+=1
                    if pmask.all() and not pfull:pfull=True;gained+=5
                    stock+=gained;pbait+=gained
                # Timestamp all credits at the actual purchase/claim/collection event.
                pc=0;fc=0;gc=0
                for k in range(len(costs)):pc+=purchased[k]*pack_coins[k]
                for k in range(freelevel):fc+=free_coins[k]
                ucount=seen.sum()
                for k in range(len(graph_gates)):
                    if ucount>=graph_gates[k]:gc+=graph_coins[k]
                wallet=int(stats[player,2])+pc+fc+gc
                if milestones is not None:
                    for g in range(len(goals)):
                        if milestones[player,g,0]<0 and wallet>=goals[g]:
                            milestones[player,g,0]=cash;milestones[player,g,1]=caught;milestones[player,g,2]=day+1
                if player==trace_player:
                    event_trace[ne,:16]=np.array([day+1,stats[player,7],caught,cash,stats[player,2],stats[player,3],stats[player,4],stats[player,5],fc,pc,gc,wallet,paidlevel,freelevel,ucount,stats[player,6]])
                    event_trace[ne,16:]=purchased
                    ne+=1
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
                            if k==4 and bp_mode==-1:continue
                            if release_days is not None and day+1<release_days[k]:continue
                            if purchased[k]>=limits[k] or cash+costs[k]>cap:continue
                            if purchase_quota is not None and purchased[k]>=purchase_quota[k]:continue
                            if k==5 and caught<20:continue
                            if daily_limits is not None and daily_limits[k]>0 and daily_bought[k]>=daily_limits[k]:continue
                            if 6<=k<14:
                                j=k-6
                                if caught<gates[j]:continue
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
                    purchased[buy]+=1;daily_bought[buy]+=1;cash+=costs[buy]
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
                            newmask|=1<<t;new+=1
                            if target_mode==0:gain+=HIT_CURRENT[quality[f]-1]
                            else:gain+=LAST[oq] if newmask==7 else FIRST[oq]
                done=newmask==7
                complete=(200 if target_mode==0 else COMPLETE[oq]) if done else 0
                mult=10000 if rod==0 else 12000 if rod==1 else 16000 if rod==2 else 20000
                if confirmed_bonus==0:mult=10000
                # Basis: every caught fish receives Point; batch floor; targets unmultiplied.
                opart=allpoint*mult//10000;bpart=gain;cpart=complete
                paid=opart+bpart+cpart
                shadow=allpoint*mult//10000
                end=caught+batch
                for j in range(hitbefore,hitbefore+new):
                    stats[player,9+j]+=end-round_start;stats[player,12+j]+=1
                    if round_no==1:stats[player,18+j]=end
                for k,value in [(2,paid),(3,opart),(4,bpart),(5,cpart),(7,1),(15,rebate),(21,shadow)]:stats[player,k]+=value
                for k,value in [(1,1),(5,rebate),(7,opart),(8,bpart),(9,cpart),(10,int(done)),(12,paid),(13,shadow)]:days[player,day,k]+=value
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
            daily_package_gift[player,day]=daily_final_bait
            puzzle_daily[player,day,0]=pmask.sum();puzzle_daily[player,day,1]=pr.sum()+pcols.sum();puzzle_daily[player,day,2]=pbait;puzzle_daily[player,day,3]=int(pfull)
            wallets[player,day]=wallet
            uniques[player,day]=seen.sum()
            purchases[player,day]=purchased
            bp_levels[player,day,0]=freelevel;bp_levels[player,day,1]=paidlevel
            days[player,day,0]=caught-startcaught;days[player,day,2]=cash-startcash;days[player,day,11]=stock
        stats[player,0]=cash;stats[player,1]=caught;stats[player,16]=days[player,:,6].sum()
        stats[player,17]=stock;stats[player,22]=freelevel
    return stats,days,trace[:nt],purchases,bp_levels,uniques,wallets,event_trace[:ne],puzzle_daily,daily_package_gift
