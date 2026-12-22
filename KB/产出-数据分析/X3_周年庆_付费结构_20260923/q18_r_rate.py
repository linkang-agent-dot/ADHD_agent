import json, re
B=r"C:\ADHD_agent\KB\产出-数据分析\X3_周年庆_付费结构_20260923"
q2=json.load(open(B+r"\q2.json",encoding="utf-8"))
h=open(r"C:\ADHD_agent\KB\产出-数据分析\节日日报_实时\X3周年庆日报_latest.html",encoding="utf-8").read()
m=re.search(r'(?:const|let|var)\s+moduleR\s*=\s*',h); e=h.find(";\n",m.end()); mr=json.loads(h[m.end():e])
R=["超R","大R","中R","小R"]
L=["## 周年庆（96服，09-04~09-22，R级=09-03快照）"]
L.append("R级 | 总付费人数 | 节日付费人数 | 付费率 | 节日流水 | 付费ARPU | ARPPU")
T=[0,0,0.0]
rt={x["rb"]:x for x in q2["r_tot"]}
for r in R:
    x=rt[r]; p=int(x["payers"]); fp=int(x["fest_payers"]); fr=float(x["fest_rev"])
    T[0]+=p; T[1]+=fp; T[2]+=fr
    L.append(f"{r} | {p} | {fp} | {fp/p:.1%} | ${fr:,.0f} | ${fr/p:,.1f} | ${fr/fp:,.1f}")
L.append(f"合计 | {T[0]} | {T[1]} | {T[1]/T[0]:.1%} | ${T[2]:,.0f} | ${T[2]/T[0]:,.1f} | ${T[2]/T[1]:,.1f}")
L.append(f"\n## 马戏节同期对照（日报口径 {mr['win']}，87服；节日付费人数日报没给，只能算付费ARPU）")
for r in R:
    p=mr["valentine"]["payers"][r]; rev=sum(v["rev"] for v in mr["valentine"]["byR"][r].values())
    p2=mr["summer"]["payers"][r]; rev2=sum(v["rev"] for v in mr["summer"]["byR"][r].values())
    L.append(f"{r}: 马戏 总付费{p} 节日流水${rev:,.0f} 付费ARPU ${rev/p:,.1f} | 周年(日报同口径) 总付费{p2} 付费ARPU ${rev2/p2:,.1f} | 变化 {rev2/p2/(rev/p)-1:+.0%}")
open(B+r"\q18_r_rate.txt","w",encoding="utf-8").write("\n".join(L))
