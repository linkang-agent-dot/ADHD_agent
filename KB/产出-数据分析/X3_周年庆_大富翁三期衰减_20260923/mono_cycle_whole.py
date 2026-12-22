# -*- coding: utf-8 -*-
"""拉通整个大富翁线（09-07 W1 开场 ~ 取数时刻），把三期当一条线看：每人累计、累计新买家、周环比、头部。"""
import sys, json, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
from _datain_api import execute_sql
import x3_anniversary_daily as A
src=open(r"C:\ADHD_agent\KB\产出-数据分析\X3_周年庆_大富翁三期衰减_20260923\mono_decay_query.py",encoding="utf-8").read().split("ids=lambda")[0].replace("sys.stdout = io.TextIOWrapper","_x = (lambda *a,**k:None)"); ns={}; exec(src,ns)
ids=lambda l: ",".join(f"'{x}'" for x in l)
fams=dict(ach=[x for p in ns["PERIODS"].values() for x in p["ach"]], **ns["SHARED"])
allids=[x for l in fams.values() for x in l]
where=f"o.pay_status=1 AND {A.utc_range_where('2026-09-07','2026-09-23')} {ns['SF']}"
per=execute_sql(f"""SELECT o.user_id, {A.UD} d, round(sum({A.REV_EXPR}),2) rev FROM v1090.ods_user_order o
  WHERE {where} AND o.iap_id IN ({ids(allids)}) GROUP BY 1,2""","TRINO_HF")
tot=execute_sql(f"""SELECT count(distinct o.user_id) p, round(sum({A.REV_EXPR}),2) rev FROM v1090.ods_user_order o WHERE {where}""","TRINO_HF")[0]
# 节日开场 09-04 ~ 09-06 全游戏基线（大富翁开之前）
pre=execute_sql(f"""SELECT {A.UD} d, count(distinct o.user_id) p, round(sum({A.REV_EXPR}),0) rev FROM v1090.ods_user_order o
  WHERE o.pay_status=1 AND {A.utc_range_where('2026-09-04','2026-09-06')} {ns['SF']} GROUP BY 1 ORDER BY 1""","TRINO_HF")
# R 级：活动前一天快照
rk=execute_sql(f"""WITH b AS (SELECT o.user_id, sum({A.REV_EXPR}) t FROM v1090.ods_user_order o WHERE {where} AND o.iap_id IN ({ids(allids)}) GROUP BY 1)
  SELECT {A.RCLASS} rb, count(*) n, round(sum(b.t),0) rev FROM b LEFT JOIN {A.rl_join('2026-09-06')} rl ON rl.user_id=b.user_id LEFT JOIN {A.ltv_join('2026-09-06')} lt ON lt.user_id=b.user_id GROUP BY 1""","TRINO_HF")
json.dump(dict(per=per,tot=tot,pre=pre,rk=rk),open(r"C:\ADHD_agent\KB\产出-数据分析\X3_周年庆_大富翁三期衰减_20260923\mono_cycle_whole.json","w",encoding="utf-8"),ensure_ascii=False,default=str)
print(len(per), tot, pre, rk)
