# -*- coding: utf-8 -*-
"""9 月验收③：周年各期（FINAL 分期 P1 09-04~14 / P2 ~21 / P3 ~28 / P4 ~10-05，均 08:00 切）各玩法线收入 ÷ 同期成熟服大盘。
线映射 = 周年 FINAL compute.py 的 LINE（模块名来自 x3_anniversary_daily PACK_OVERRIDE）。产出 modules_sep.json"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from defs import *
from q import q
d = load()
lm = {p: LINE.get(m, "其他/未归类") for p, m in d["an_mod"].items()}
CASE = "CASE o.iap_id " + " ".join(f"WHEN '{k}' THEN '{v}'" for k, v in lm.items()) + " END"
PH = ("CASE WHEN o.created_at < TIMESTAMP '2026-09-14 08:00:00' THEN 'P1(09-04~14)' "
      "WHEN o.created_at < TIMESTAMP '2026-09-21 08:00:00' THEN 'P2(09-14~21)' "
      "WHEN o.created_at < TIMESTAMP '2026-09-28 08:00:00' THEN 'P3(09-21~28)' ELSE 'P4(09-28~10-05)' END")
sql = f"""SELECT ph, ln, round(sum(r),0) rev, count(distinct uid) u FROM (
 SELECT {PH} ph, COALESCE({CASE},'非节日') ln, {USD} r, o.user_id uid FROM v1090.ods_user_order o
 WHERE o.pay_status=1 AND o.partition_date BETWEEN '2026-09-03' AND '2026-10-06' AND {SF}
   AND o.created_at >= TIMESTAMP '{AN0}' AND o.created_at < TIMESTAMP '{AN1}') t
 GROUP BY ROLLUP(ph, ln)"""
rows = q(sql)
assert len(rows) < 1000
json.dump(rows, open(os.path.join(HERE, "modules_sep.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
tot = {r["ph"]: float(r["rev"]) for r in rows if r["ln"] is None and r["ph"]}
for ph in sorted(tot):
    print(ph, f"大盘 ${tot[ph]:,.0f}")
    for r in sorted([r for r in rows if r["ph"] == ph and r["ln"]], key=lambda r: -float(r["rev"])):
        print(f"   {r['ln']:14s} ${float(r['rev']):>8,.0f}  {float(r['rev'])/tot[ph]*100:5.1f}%  买家{r['u']}")
