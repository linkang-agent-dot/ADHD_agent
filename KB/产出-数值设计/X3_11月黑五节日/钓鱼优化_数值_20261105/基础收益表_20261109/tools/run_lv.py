import json
from sim import *
def run_frozen(n,batch,exp,seed=3):
    rng=random.Random(seed)
    tier,targets=gen_targets('21760001',exp,rng); hit=set()
    pool=DROPS[level('21760001',exp)['DropPoolID']]
    pt=h=c=0; used=0; rounds=0
    while used<n:
        cat=[wpick(pool,lambda x:x[1],rng)[0] for _ in range(batch)]
        pt+=sum(int(FISH[f]['Point']) for f in cat)
        new=[f for f in dict.fromkeys(cat) if f in targets and f not in hit]
        for f in new: h+=HIT_CUR[int(FISH[f]['Quality'])]
        if new and all((t in hit) or (t in new) for t in set(targets)):
            c+=COMP_CUR; rounds+=1; tier,targets=gen_targets('21760001',exp,rng); hit=set()
        else: hit|=set(new)
        used+=batch
    return dict(point=pt/used,hit=h/used,comp=c/used,bait_per_round=used/max(rounds,1))
if __name__=="__main__":
    out={}
    for l in LV:
        if l['FarmID']!='21760001': continue
        e=int(l['ExpThreshold'])
        for name,b in [('免费竿',1),('跳过动画竿',50)]:
            r=run_frozen(150000,b,e); out[f"{l['Level']}|{name}"]=dict(r,exp=e)
            print(l['Level'],e,name,{k:round(v,3) for k,v in r.items()},flush=True)
    json.dump(out,open('perlevel.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
