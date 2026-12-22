import json
from sim import *
CK=[20,70,170,320,520,820,1320,2000,3000]
def run_ck(batch,bonus_bp,seed,hm='cur'):
    rng=random.Random(seed); exp=0
    tier,targets=gen_targets('21760001',0,rng); hit=set(); caught=set()
    acc=dict(point=0,hit=0,comp=0,refund=0); res={}
    used=0; ck=list(CK)
    while ck:
        b=min(batch,ck[0]-used)
        pool=DROPS[level('21760001',exp)['DropPoolID']]
        cat=[wpick(pool,lambda x:x[1],rng)[0] for _ in range(b)]
        acc['point']+=sum(int(FISH[f]['Point']) for f in cat)*(10000+bonus_bp)//10000
        new=[f for f in dict.fromkeys(cat) if f in targets and f not in hit]
        for f in new: acc['hit']+=HIT_CUR[int(FISH[f]['Quality'])] if hm=='cur' else {1:2,2:5,3:10}[tier]
        comp=len(new)>0 and all((t in hit) or (t in new) for t in set(targets))
        hit|=set(new)
        if comp:
            acc['comp']+=COMP_CUR if hm=='cur' else {1:62,2:120,3:240}[tier]
            tier,targets=gen_targets('21760001',exp,rng); hit=set()
        for f in cat:
            if f not in caught: caught.add(f); acc['refund']+=int(FISH[f]['ActivationBaitCount'])
        exp+=b; used+=b
        if used==ck[0]:
            res[ck.pop(0)]=dict(acc,caught=len(caught))
    return res
out={}
for name,b,bp in [('免费竿',1,0),('跳过动画竿',50,0)]:
    S=300
    agg={n:defaultdict(float) for n in CK}
    for s in range(S):
        r=run_ck(b,bp,1000+s)
        for n in CK:
            for k,v in r[n].items(): agg[n][k]+=v/S
    out[name]={n:dict(agg[n]) for n in CK}
    for n in CK: print(name,n,{k:round(v,2) for k,v in agg[n].items()},flush=True)
json.dump(out,open('newplayer.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
