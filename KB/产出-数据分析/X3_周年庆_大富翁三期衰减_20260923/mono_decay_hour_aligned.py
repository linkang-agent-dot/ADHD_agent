# -*- coding: utf-8 -*-
"""W3 未跑完 ⇒ 按「开场后 32 小时」(D0 全天 + D1 UTC 0-7 点) 三期对齐，分家族 + 同窗付费人数分母。"""
import sys, json, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
from _datain_api import execute_sql
from datetime import datetime, timedelta
import x3_anniversary_daily as A
src=open(r"C:\ADHD_agent\KB\产出-数据分析\X3_周年庆_大富翁三期衰减_20260923\mono_decay_query.py",encoding="utf-8").read().split("ids=lambda")[0].replace("sys.stdout = io.TextIOWrapper","_x = (lambda *a,**k:None)"); ns={}; exec(src,ns)
ids=lambda l: ",".join(f"'{x}'" for x in l)
UTS="(o.created_at - INTERVAL '8' HOUR)"
H=32; res={}
for name,p in ns["PERIODS"].items():
    fams=dict(ach=p["ach"], **ns["SHARED"]); allids=[x for l in fams.values() for x in l]
    fam="CASE "+" ".join(f"WHEN o.iap_id IN ({ids(l)}) THEN '{k}'" for k,l in fams.items())+" END"
    t0=p["d0"]+" 00:00:00"; t1=(datetime.strptime(p["d0"],"%Y-%m-%d")+timedelta(hours=H)).strftime("%Y-%m-%d %H:%M:%S")
    d1=(datetime.strptime(p["d0"],"%Y-%m-%d")+timedelta(days=2)).strftime("%Y-%m-%d")
    where=f"o.pay_status=1 AND o.partition_date BETWEEN '{p['d0']}' AND '{d1}' AND {UTS} >= TIMESTAMP '{t0}' AND {UTS} < TIMESTAMP '{t1}' {ns['SF']}"
    tot=execute_sql(f"""SELECT count(distinct o.user_id) p, count(distinct CASE WHEN o.iap_id IN ({ids(allids)}) THEN o.user_id END) b,
       round(sum(CASE WHEN o.iap_id IN ({ids(allids)}) THEN {A.REV_EXPR} ELSE 0 END),2) rev, round(sum({A.REV_EXPR}),2) allrev FROM v1090.ods_user_order o WHERE {where}""","TRINO_HF")[0]
    fr=execute_sql(f"""SELECT {fam} fam, round(sum({A.REV_EXPR}),2) rev, count(distinct o.user_id) u FROM v1090.ods_user_order o
       WHERE {where} AND o.iap_id IN ({ids(allids)}) GROUP BY 1""","TRINO_HF")
    res[name]=dict(win=[t0,t1],**tot,fams={r["fam"]:dict(rev=float(r["rev"]),u=int(r["u"])) for r in fr}); print(name,res[name])
json.dump(res,open(r"C:\ADHD_agent\KB\产出-数据分析\X3_周年庆_大富翁三期衰减_20260923\mono_decay_h32.json","w",encoding="utf-8"),ensure_ascii=False,default=str)
