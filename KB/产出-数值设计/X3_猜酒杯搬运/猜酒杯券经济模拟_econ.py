import sys
sys.stdout.reconfigure(encoding='utf-8')
T={1:1,2:3,3:5.52,4:8.73,5:12.49,6:17.07,7:22.12}
def cups(L): return 3 if L<=20 else 4 if L<=40 else 5 if L<=60 else 6 if L<=80 else 7
# level rewards: L1 20 tickets; magnifiers at these levels (from Reward 923xx)
LV_MAG={33:1,38:1,43:1,48:1,53:2,58:2,73:3,78:3,83:4,93:6,98:9}
THR=[10,50,100,150,200,300,400,500,600,700,800,900,1000,1100,1200,1300,1400,1600,1800,2000]
def run(spend, ach, rch, free_t, free_m, verbose=False):
    # ach: list of (price, unlockLevel, T, M); rch: list of (usd_threshold, T, M)
    t=free_t+20; m=free_m; consumed=0; claimed=set(); L=1; budget=spend; spent=0; bought=set(); rgot=set()
    def refresh():
        nonlocal t,m,spent,budget
        changed=True
        while changed:
            changed=False
            for i,(p,ul,at,am) in enumerate(ach):
                if i not in bought and L-1>=ul and spent+p<=spend:
                    bought.add(i); spent+=p; t+=at; m+=am; changed=True
            for j,(th,rt,rm) in enumerate(rch):
                if j not in rgot and spend>=th:   # assume other festival spend fills recharge
                    rgot.add(j); t+=rt; m+=rm; changed=True
    refresh()
    while L<=100:
        n=cups(L); k=min(m,n-1) if n>=5 else 0; cost=T[n-k] if n-k>=1 else 0
        if L==1: cost=T[3]
        if t<cost: break
        t-=cost; m-=k; consumed+=cost
        for th in THR:
            if consumed>=th and th not in claimed: claimed.add(th); m+=1
        m+=LV_MAG.get(L,0)
        L+=1; refresh()
    return L-1
ACH_LV=[1,5,10,20,30,40,50,60,80,100]; ACH_P=[0.99,1.99,4.99,9.99,19.99,29.99,49.99,99.99,99.99,99.99]
RCH_USD=[10,40,100,200,400,700,1000,1300,1600,2000]
OLD_A=[(p,l,t,mm) for p,l,t,mm in zip(ACH_P,ACH_LV,[200,400,1000,2000,4000,6000,10000,20000,20000,20000],[1,2,5,10,20,30,50,100,100,100])]
OLD_R=list(zip(RCH_USD,[1000,3000,6000,10000,20000,30000,30000,30000,30000,40000],[5,15,30,50,100,150,150,150,150,200]))
NEW_A=[(p,l,t,mm) for p,l,t,mm in zip(ACH_P,ACH_LV,[1,2,4,4,6,11,18,40,46,46],[0,0,0,1,2,2,3,5,5,5])]
NEW_R=list(zip(RCH_USD,[4,10,16,27,54,80,80,80,80,110],[0,0,1,2,4,6,6,6,6,7]))
for name,A,R,ft,fm in [("现版(商店不限)",OLD_A,OLD_R,450,0),("新版",NEW_A,NEW_R,150,10)]:
    print(name, [(s,run(s,A,R,ft,fm)) for s in [0,10,50,100,200,300,500,800,1000,1500,2000]])
