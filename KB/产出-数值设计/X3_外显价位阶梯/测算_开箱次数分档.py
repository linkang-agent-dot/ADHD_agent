import json, numpy as np, collections as C
d=json.load(open(r"C:\ADHD_agent\KB\产出-数据分析\X3_周年庆_付费结构_20260923\q15_opens.json",encoding="utf-8"))
L=[]
op=np.array([float(x["opens"]) for x in d]); rv=np.array([float(x["rev"]) for x in d])
# 每次开箱的花费（只看有付费的人）
m=rv>0; k=np.median(rv[m]/op[m]); L.append(f"开箱≥500次 {len(d)}人；有付费的人 每次开箱花费中位 ${k:.3f}")
bands=[(500,1500),(1500,2500),(2500,3500),(3500,4500),(4500,5000),(5000,1e9)]
for a,b in bands:
    sel=(op>=a)&(op<b); r=rv[sel]
    rb=C.Counter(x["rb"] for x,s in zip(d,sel) if s)
    L.append(f"开箱 {a}-{b if b<1e8 else '+'}: {sel.sum()}人 花费中位 ${np.median(r) if len(r) else 0:.0f} (p25 ${np.percentile(r,25) if len(r) else 0:.0f} / p75 ${np.percentile(r,75) if len(r) else 0:.0f}) | {dict(rb)}")
for t in [2500,3000,3500,4000,5000]:
    sel=op>=t; rb=C.Counter(x["rb"] for x,s in zip(d,sel) if s)
    near=(op>=t)&(op<t*1.15)
    L.append(f"≥{t}次: {sel.sum()}人 {dict(rb)} | 刚过门槛(≤+15%)的人花费中位 ${np.median(rv[near]) if near.sum() else 0:.0f} n={near.sum()}")
open(r"C:\Users\linkang\AppData\Local\Temp\claude\C--Users-linkang\eed42a68-d185-4b13-ac3a-730933a0e0a4\scratchpad\opens_out.txt","w",encoding="utf-8").write("\n".join(L))
