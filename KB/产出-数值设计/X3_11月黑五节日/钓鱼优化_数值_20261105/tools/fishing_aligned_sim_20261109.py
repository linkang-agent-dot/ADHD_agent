"""17:54隔离模拟：保留真实钓鱼/购饵路径；普通Point按10:1跨批累计，三目标1+1+1+3。"""
import numpy as np
from numba import njit
from fishing_experience_20261109 import draw_targets
FIRST=np.array([1,1,1],np.int64)
LAST=np.array([1,1,1],np.int64)
COMPLETE=np.array([3,3,3],np.int64)

@njit(cache=True)
def run_aligned(n,seed,policy,pace,thresholds,prob,cdf,points,quality,rebates,qweights,
        costs,baits,aids,limits,gates,bpfree,bppaid,bpaid,trace_player=-1,budget_cents=9993,purchase_quota=None,milestones=None):
    purchases=np.zeros((n,7,len(costs)),np.int64);bp_levels=np.zeros((n,7,2),np.int64);uniques=np.zeros((n,7),np.int64)
    stats=np.zeros((n,23));days=np.zeros((n,7,14));trace=np.zeros((20000,20));nt=0
    for player in range(n):
        np.random.seed(seed+player*1009)
        carry_o=0;carry_b=0;carry_c=0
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
                carry_o+=ordinary*mult*1000;carry_b+=gain*mult*10000;carry_c+=complete*mult*10000
                opart=carry_o//100000000;bpart=carry_b//100000000;cpart=carry_c//100000000
                carry_o%=100000000;carry_b%=100000000;carry_c%=100000000
                paid=opart+bpart+cpart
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
            uniques[player,day]=seen.sum()
            purchases[player,day]=purchased
            bp_levels[player,day,0]=freelevel;bp_levels[player,day,1]=paidlevel
            days[player,day,0]=caught-startcaught;days[player,day,2]=cash-startcash;days[player,day,11]=stock
        stats[player,0]=cash;stats[player,1]=caught;stats[player,16]=days[player,:,6].sum()
        stats[player,17]=stock;stats[player,22]=freelevel
    return stats,days,trace[:nt],purchases,bp_levels,uniques
