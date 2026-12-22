import sys,os,itertools,json
sys.path.insert(0,r"C:\ADHD_agent\KB\产出-数值设计\X3_挖孔搬运\tools")
import dig_budget_param as B
W=os.path.dirname(os.path.abspath(__file__))
WIN=[int(l.split('\t')[0]) for l in open(os.path.join(W,'dig_welfare_windows_8501.txt'),encoding='utf-8') if l.strip()]
WREW=[3,5,6,10,12,15,18,21,25,40,55,70,80,100,120]   # 福利关 -1..-15 FreeReward 铲
WIN=sorted(WIN)[:15]
P=B.PACK
cum=[0]
for l in range(1,101): cum.append(cum[-1]+B.NEED[l])
def lvl_of(sh): return max(i for i in range(101) if cum[i]<=sh)
def settle(paid):
    sh=20+B.EXTRA_FREE+paid
    for _ in range(30):
        L=lvl_of(sh); new=20+B.EXTRA_FREE+paid+sum(r for w,r in zip(WIN,WREW) if w<=L)
        if new==sh: break
        sh=new
    return sh,lvl_of(sh)
cand=[('BP至尊208562',19.99,B.BP_SUPER['sh'],0),('BP高级208561',9.99,B.BP_ADV['sh'],0)]
cand+=[(f'连锁{p}',P[p]['usd'],P[p]['sh'],0) for p in B.CHAIN_PAID[:4]]
gates=dict((p,g) for g,p in B.ACH)
cand+=[(f'成就{p}(≥L{gates[p]})',P[p]['usd'],P[p]['sh'],gates[p]) for p in ['208511','208512','208513','208514','208515','208516','208517']]
cand+=[('锚点13701',4.99,30,0),('锚点13702',9.99,50,0)]
order=[f'连锁{p}' for p in B.CHAIN_PAID[:4]]
def total(sel):
    chain=[c[0] for c in sel if c[0].startswith('连锁')]
    if chain!=order[:len(chain)]: return None
    usd=sum(c[1] for c in sel)
    rech=sum(s for th,s in B.RECH if usd>=th)+5*min(7,sum(1 for c in sel if c[1]>=4.99))
    base,Lb=settle(sum(c[2] for c in sel if c[3]==0)+rech)
    if any(c[3]>Lb for c in sel if c[3]>0): return None   # 简化：门槛包须靠非门槛来源先够到
    sh,L=settle(sum(c[2] for c in sel)+rech)
    return usd,sh,L
print('WIN',WIN)
for target in map(int,sys.argv[1:]):
    best=None
    for n in range(0,8):
        for sel in itertools.combinations(cand,n):
            r=total(sel)
            if r and r[1]>=target and (best is None or r[0]<best[0][0]-1e-9): best=(r,[c[0] for c in sel])
    (usd,sh,L),buy=best
    print(f"{target} 分: 最低 ${usd:.2f} → 共消耗 {sh:.0f} 铲，推进到第 {L} 关；买法 {buy}")
