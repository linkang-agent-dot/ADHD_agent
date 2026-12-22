import json
B=r"C:\ADHD_agent\KB\产出-数据分析\X3_周年庆_付费结构_20260923"
q=json.load(open(B+r"\q2.json",encoding="utf-8"))
den={x["rb"]:int(x["payers"]) for x in q["r_tot"]}
R=["超R","大R","中R","小R"]
L=[]
for iap,nm in [("19242","赛米拉 $99.99"),("19244","月影华裳本体 $49.99（对照）")]:
    rows={x["rb"]:x for x in q["iap_r"] if str(x["iap_id"])==iap}
    L.append(f"## {iap} {nm}")
    tb=tr=0
    for r in R:
        x=rows.get(r,{}); b=int(x.get("buyers",0)); v=float(x.get("rev",0)); tb+=b; tr+=v
        L.append(f"{r} | 总付费{den[r]} | 买家{b} | 付费率{b/den[r]:.1%} | 收入${v:,.0f} | 付费ARPU ${v/den[r]:.2f}")
    tot=sum(den[r] for r in R)
    L.append(f"合计 | 总付费{tot} | 买家{tb} | 付费率{tb/tot:.1%} | 收入${tr:,.0f} | 付费ARPU ${tr/tot:.2f}")
open(B+r"\q19_p99_rate.txt","w",encoding="utf-8").write("\n".join(L))
