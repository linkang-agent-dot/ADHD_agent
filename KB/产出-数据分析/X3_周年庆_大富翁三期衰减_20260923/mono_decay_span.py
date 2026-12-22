# -*- coding: utf-8 -*-
"""W1 开场到今天的连续逐日（含 09-14/15、09-21 空档日），全部大富翁付费件 + 当日全游戏分母。"""
import sys, json, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
from _datain_api import execute_sql
import x3_anniversary_daily as A
src=open(r"C:\ADHD_agent\KB\产出-数据分析\X3_周年庆_大富翁三期衰减_20260923\mono_decay_query.py",encoding="utf-8").read().split("ids=lambda")[0].replace("sys.stdout = io.TextIOWrapper","_x = (lambda *a,**k:None)"); ns={}; exec(src,ns)
ids=lambda l: ",".join(f"'{x}'" for x in l)
fams=dict(ach=[x for p in ns["PERIODS"].values() for x in p["ach"]], **ns["SHARED"])
allids=[x for l in fams.values() for x in l]
fam="CASE "+" ".join(f"WHEN o.iap_id IN ({ids(l)}) THEN '{k}'" for k,l in fams.items())+" END"
where=f"o.pay_status=1 AND {A.utc_range_where('2026-09-07','2026-09-23')} {ns['SF']}"
a=execute_sql(f"SELECT {A.UD} d, {fam} fam, round(sum({A.REV_EXPR}),0) rev, count(distinct o.user_id) u FROM v1090.ods_user_order o WHERE {where} AND o.iap_id IN ({ids(allids)}) GROUP BY 1,2 ORDER BY 1","TRINO_HF")
b=execute_sql(f"SELECT {A.UD} d, count(distinct o.user_id) p, round(sum({A.REV_EXPR}),0) rev, count(distinct CASE WHEN o.iap_id IN ({ids(allids)}) THEN o.user_id END) mb FROM v1090.ods_user_order o WHERE {where} GROUP BY 1 ORDER BY 1","TRINO_HF")
json.dump(dict(fam=a,day=b),open(r"C:\ADHD_agent\KB\产出-数据分析\X3_周年庆_大富翁三期衰减_20260923\mono_decay_span.json","w",encoding="utf-8"),ensure_ascii=False,default=str)
F={}
for r in a: F.setdefault(r["d"],{})[r["fam"]]=float(r["rev"])
for r in b:
    f=F.get(r["d"],{}); t=sum(f.values())
    print(r["d"], f"大富翁${t:,.0f} 买家{r['mb']} 付费人{r['p']} 全游戏${float(r['rev']):,.0f} 占比{100*t/float(r['rev']):.1f}% 人均${t/int(r['p']):.2f} |", " ".join(f"{k}{f.get(k,0):.0f}" for k in ["bp","ach","piggy","compass","ticket"]))
