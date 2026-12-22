# -*- coding: utf-8 -*-
"""周年大富翁三期(14 个开放日: W1 7 + W2 5 + W3 D0-D1 2) vs 马戏大富翁 102803 单期 14 天(07-31~08-13)。
各自服段(周年93/马戏87)出率；再限两边共同服做稳健性检验。马戏 08-20 起另有 20 服第二批，不计。"""
import sys, json, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
from _datain_api import execute_sql
import x3_anniversary_daily as A
from datetime import datetime, timedelta
src=open(r"C:\ADHD_agent\KB\产出-数据分析\X3_周年庆_大富翁三期衰减_20260923\mono_decay_query.py",encoding="utf-8").read().split("ids=lambda")[0].replace("sys.stdout = io.TextIOWrapper","_x = (lambda *a,**k:None)"); ns={}; exec(src,ns)
ids=lambda l: ",".join(f"'{x}'" for x in l)
days=lambda a,b:[(datetime.strptime(a,"%Y-%m-%d")+timedelta(days=i)).strftime("%Y-%m-%d") for i in range((datetime.strptime(b,"%Y-%m-%d")-datetime.strptime(a,"%Y-%m-%d")).days+1)]
ANN_S=ns["SERVERS"]; CIR_S=A._CIRCUS_SERVERS.split(","); COMMON=[s for s in ANN_S if s in CIR_S]
CASES={
 "周年三期": dict(fams=dict(ach=[x for p in ns["PERIODS"].values() for x in p["ach"]], **ns["SHARED"]),
                days=days("2026-09-07","2026-09-13")+days("2026-09-16","2026-09-20")+days("2026-09-21","2026-09-22"), S=ANN_S),
 "马戏单期": dict(fams=dict(ach=list(range(2801012,2801023)), bp=[130047,130048], piggy=ns["SHARED"]["piggy"], compass=ns["SHARED"]["compass"], ticket=ns["SHARED"]["ticket"]),
                days=days("2026-07-31","2026-08-13"), S=CIR_S),
}
out={}
for name,c in CASES.items():
  for seg,S in [("本服段",c["S"]),("共同服",COMMON)]:
    allids=[x for l in c["fams"].values() for x in l]
    fam="CASE "+" ".join(f"WHEN o.iap_id IN ({ids(l)}) THEN '{k}'" for k,l in c["fams"].items())+" END"
    dl=",".join(f"'{d}'" for d in c["days"])
    where=f"o.pay_status=1 AND o.partition_date BETWEEN '{c['days'][0]}' AND '{(datetime.strptime(c['days'][-1],'%Y-%m-%d')+timedelta(days=1)).strftime('%Y-%m-%d')}' AND {A.UD} IN ({dl}) AND TRY_CAST(o.server_id AS INTEGER) IN ({','.join(S)})"
    per=execute_sql(f"SELECT o.user_id, {A.UD} d, {fam} fam, round(sum({A.REV_EXPR}),2) rev FROM v1090.ods_user_order o WHERE {where} AND o.iap_id IN ({ids(allids)}) GROUP BY 1,2,3","TRINO_HF")
    den=execute_sql(f"SELECT count(distinct o.user_id) p, round(sum({A.REV_EXPR}),0) rev FROM v1090.ods_user_order o WHERE {where}","TRINO_HF")[0]
    dd=execute_sql(f"SELECT {A.UD} d, count(distinct o.user_id) p, round(sum({A.REV_EXPR}),0) rev FROM v1090.ods_user_order o WHERE {where} GROUP BY 1","TRINO_HF")
    out[f"{name}|{seg}"]=dict(days=c["days"],servers=len(S),per=per,den=den,dd=dd); print(name,seg,len(S),len(per),den)
json.dump(out,open(r"C:\ADHD_agent\KB\产出-数据分析\X3_周年庆_大富翁三期衰减_20260923\mono_vs_circus.json","w",encoding="utf-8"),ensure_ascii=False,default=str)
