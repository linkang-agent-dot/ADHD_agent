# -*- coding: utf-8 -*-
"""把周年三期拆成 W1 / W2 单列，接在「周年三期」后面和马戏比（共同 62 服 + 各自服段两套）。"""
import sys, json, io, statistics as st
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
from _datain_api import execute_sql
import x3_anniversary_daily as A
from datetime import datetime, timedelta
base=r"C:\ADHD_agent\KB\产出-数据分析\X3_周年庆_大富翁三期衰减_20260923"
src=open(base+r"\mono_decay_query.py",encoding="utf-8").read().split("ids=lambda")[0].replace("sys.stdout = io.TextIOWrapper","_x = (lambda *a,**k:None)"); ns={}; exec(src,ns)
d=json.load(open(base+r"\mono_vs_circus.json",encoding="utf-8"))
days=lambda a,b:[(datetime.strptime(a,"%Y-%m-%d")+timedelta(days=i)).strftime("%Y-%m-%d") for i in range((datetime.strptime(b,"%Y-%m-%d")-datetime.strptime(a,"%Y-%m-%d")).days+1)]
ANN_S=ns["SERVERS"]; CIR_S=A._CIRCUS_SERVERS.split(","); COMMON=[s for s in ANN_S if s in CIR_S]
SUB={"W1":days("2026-09-07","2026-09-13"),"W2":days("2026-09-16","2026-09-20")}
res={}
for seg,S in [("共同服",COMMON),("本服段",ANN_S)]:
    per=d[f"周年三期|{seg}"]["per"]
    for k,dl in SUB.items():
        rows=[r for r in per if r["d"] in dl]
        where=f"o.pay_status=1 AND {A.utc_range_where(dl[0],dl[-1])} AND TRY_CAST(o.server_id AS INTEGER) IN ({','.join(S)})"
        den=execute_sql(f"SELECT count(distinct o.user_id) p, round(sum({A.REV_EXPR}),0) rev FROM v1090.ods_user_order o WHERE {where}","TRINO_HF")[0]
        U={};F={};D={}
        for r in rows:
            x=float(r["rev"]); U[r["user_id"]]=U.get(r["user_id"],0)+x; F[r["fam"]]=F.get(r["fam"],0)+x; D[r["d"]]=D.get(r["d"],0)+x
        vals=sorted(U.values(),reverse=True); tot=sum(vals); n=len(vals); p=int(den["p"])
        res[f"{k}|{seg}"]=dict(days=len(dl),rev=tot,buyers=n,payers=p,allrev=float(den["rev"]),arpu=tot/p,arppu=tot/n,med=st.median(vals),mx=vals[0],
            ge100=sum(x>=100 for x in vals),ge300=sum(x>=300 for x in vals),top20=sum(vals[:20])/tot,fam=F,daily=[round(D.get(x,0)) for x in dl])
        r=res[f"{k}|{seg}"]
        print(f"{k} {seg} {len(dl)}天 流水${tot:,.0f} 日均${tot/len(dl):,.0f} 买家{n} 占付费{100*n/p:.1f}% ARPU${r['arpu']:.2f} ARPPU${r['arppu']:.1f} 中位${r['med']:.0f} max${r['mx']:.0f} 占全游戏{100*tot/r['allrev']:.1f}% ≥100:{r['ge100']} ≥300:{r['ge300']} Top20{100*r['top20']:.1f}% 家族",{a:round(b) for a,b in F.items()},"逐日",r["daily"])
json.dump(res,open(base+r"\mono_vs_circus_periods.json","w",encoding="utf-8"),ensure_ascii=False,default=str)
