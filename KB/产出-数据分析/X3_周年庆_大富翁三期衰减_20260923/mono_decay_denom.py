# -*- coding: utf-8 -*-
"""对齐窗口的分母：各期 D0-D1 / D0-D4 / 全期 的窗内全游戏付费人数 + 大富翁买家去重。"""
import sys, json, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
sys.path.insert(0, r"C:\ADHD_agent\KB\产出-数据分析\X3_周年庆_大富翁三期衰减_20260923")
from _datain_api import execute_sql
from datetime import datetime, timedelta
import x3_anniversary_daily as A
import importlib.util
spec=importlib.util.spec_from_file_location("q", r"C:\ADHD_agent\KB\产出-数据分析\X3_周年庆_大富翁三期衰减_20260923\mono_decay_query.py")
src=open(spec.origin,encoding="utf-8").read().split("ids=lambda")[0].replace("sys.stdout = io.TextIOWrapper","_x = (lambda *a,**k:None)"); ns={}; exec(src,ns)
add=lambda d,n:(datetime.strptime(d,"%Y-%m-%d")+timedelta(days=n)).strftime("%Y-%m-%d")
ids=lambda l: ",".join(f"'{x}'" for x in l)
res={}
for name,p in ns["PERIODS"].items():
    fams=dict(ach=p["ach"], **ns["SHARED"]); allids=[x for l in fams.values() for x in l]
    for tag,end in [("D0-D1",add(p["d0"],1)),("D0-D4",add(p["d0"],4)),("全期",p["d1"])]:
        where=f"o.pay_status=1 AND {A.utc_range_where(p['d0'],end)} {ns['SF']}"
        r=execute_sql(f"""SELECT count(distinct o.user_id) p, count(distinct CASE WHEN o.iap_id IN ({ids(allids)}) THEN o.user_id END) b,
          round(sum(CASE WHEN o.iap_id IN ({ids(allids)}) THEN {A.REV_EXPR} ELSE 0 END),2) rev, round(sum({A.REV_EXPR}),2) allrev
          FROM v1090.ods_user_order o WHERE {where}""","TRINO_HF")[0]
        res.setdefault(name,{})[tag]=dict(end=end,**r); print(name,tag,end,r)
json.dump(res,open(r"C:\ADHD_agent\KB\产出-数据分析\X3_周年庆_大富翁三期衰减_20260923\mono_decay_denom.json","w",encoding="utf-8"),ensure_ascii=False,default=str)
