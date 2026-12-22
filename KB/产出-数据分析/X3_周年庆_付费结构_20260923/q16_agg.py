# 本服榜前3 × 上榜门槛：不同门槛下能发出多少张传说；4000 次对应多少钱
import json, numpy as np, collections as C
B=r"C:\ADHD_agent\KB\产出-数据分析\X3_周年庆_付费结构_20260923"
r=json.load(open(B+r"\q16_server_rank.json",encoding="utf-8"))
o=json.load(open(B+r"\q15_opens.json",encoding="utf-8"))
L=[]
# 开箱次数 ↔ 花费：有付费的人按次数分段取花费中位
op=np.array([float(x["opens"]) for x in o]); rv=np.array([float(x["rev"]) for x in o])
for a,b in [(2000,2600),(2600,3200),(3200,3800),(3800,4400),(4400,5200)]:
    m=(op>=a)&(op<b)&(rv>0); L.append(f"开箱{a}-{b}: {m.sum()}人 花费中位 ${np.median(rv[m]) if m.sum() else 0:.0f}")
# 用花费当门槛（$300）：前3名里花费>=300 的人数
top3=[x for x in r if int(x["rn"])<=3]
for thr in [200,300,400]:
    ok=[x for x in top3 if float(x["rev"])>=thr]
    srv=len({x["server_id"] for x in ok})
    L.append(f"本服前3且福箱线花费≥${thr}: {len(ok)}人 分布在{srv}个服（共96服）")
# 各服第3名的花费分布（门槛是否卡人）
third=sorted(float(x["rev"]) for x in r if int(x["rn"])==3)
L.append(f"各服第3名花费: 中位${np.median(third):.0f} p25${np.percentile(third,25):.0f} p75${np.percentile(third,75):.0f} 最高${max(third):.0f}")
first=sorted(float(x["rev"]) for x in r if int(x["rn"])==1)
L.append(f"各服第1名花费: 中位${np.median(first):.0f} p25${np.percentile(first,25):.0f} p75${np.percentile(first,75):.0f}")
open(B+r"\q16_out.txt","w",encoding="utf-8").write("\n".join(L))
