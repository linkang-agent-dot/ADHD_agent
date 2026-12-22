import json,sys,statistics as st
from sim import *
from run_lv import run_frozen
out={}
for lvn,exp,n,seeds in [(1,0,300000,4),(8,1320,1000000,6)]:
    for name,b in [('单条',1),('×5',5),('×10',10),('×20',20),('×50',50),('自动逐条',1)]:
        rs=[run_frozen(n,b,exp,seed=100*b+s+(7 if name=='自动逐条' else 0)) for s in range(seeds)]
        tot=[r['point']+r['hit']+r['comp'] for r in rs]
        agg={k:st.mean(r[k] for r in rs) for k in ('point','hit','comp','bait_per_round')}
        agg.update(batch=b,baits=n*seeds,se_total=st.stdev(tot)/len(tot)**0.5)
        out[f'{lvn}|{name}']=agg
        print(lvn,name,{k:round(v,4) for k,v in agg.items()},flush=True)
json.dump(out,open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False,indent=1)
