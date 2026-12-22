import json,sys
from sim import *
out={}
rods=[('免费竿',1,0,0),('×5竿',5,0,2000),('×10竿',10,0,6000),('跳过动画竿',50,0,10000)]
for farm in ['21760001','21760002']:
  for name,b,cur,conf in rods:
    for scen,bp in [('cur',cur),('conf',conf)]:
      for hm in ['cur','draft']:
        if scen=='conf' and hm=='draft' and False: pass
        r=run(600000,b,bp,farm=farm,start_exp=1320,seed=7,hit_mode=hm,claim_first=False)
        out[f'{farm}|{name}|{scen}|{hm}']=r
        print(farm,name,scen,hm,{k:round(v,4) if isinstance(v,float) else v for k,v in r.items()},flush=True)
json.dump(out,open('steady.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
