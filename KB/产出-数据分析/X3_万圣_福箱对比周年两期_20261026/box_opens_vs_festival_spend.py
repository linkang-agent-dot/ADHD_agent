# -*- coding: utf-8 -*-
r"""福箱开箱 ≥2500 次的人：福箱线花费 vs 整个节日花费（2026-11-02，核「开箱多花得少」是不是花在节日其他线上）。
用法: python -X utf8 box_opens_vs_festival_spend.py
口径: 万圣福箱窗口 10-16 15:46 ~ 10-26 23:59 北京；节日花费=万圣节日礼包白名单（load_festival_packs）；福箱线=box3_raw.json。
"""
import json, os, sys, importlib.util, statistics as st
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
spec = importlib.util.spec_from_file_location("hw", r"C:\ADHD_agent\skills\x3-festival-monitor\x3_halloween_daily.py")
hw = importlib.util.module_from_spec(spec); spec.loader.exec_module(hw)
d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "box3_raw.json"), encoding="utf-8"))["万圣·夜玫瑰"]
box = {r["user_id"]: r["total"] for r in d["buy"]}
q = [o for o in d["opens"] if o["opens"] >= 2500]
ids = ",".join(f"'{o['user_id']}'" for o in q)
packs = ",".join(f"'{p}'" for p in sorted(set(hw.load_festival_packs()[0])))
rows = execute_sql(f"""SELECT o.user_id u, sum(o.pay_price) fest, sum(CASE WHEN o.iap_id NOT IN ({packs}) THEN o.pay_price ELSE 0 END) other
 FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-10-15' AND '2026-10-27'
 AND o.created_at >= TIMESTAMP '2026-10-16 15:46:00' AND o.created_at < TIMESTAMP '2026-10-27 00:00:00' AND o.user_id IN ({ids}) GROUP BY 1""", "TRINO_HF") or []
tot = {r["u"]: float(r["fest"] or 0) - float(r["other"] or 0) for r in rows}
print("开箱次数 | 福箱花费 | 节日总花费 | 福箱占节日 | 服")
for o in sorted(q, key=lambda o: box.get(o["user_id"], 0))[:15]:
    b = box.get(o["user_id"], 0); f = tot.get(o["user_id"], 0)
    print(f"{o['opens']} | ${b:,.0f} | ${f:,.0f} | {b/f*100 if f else 0:.0f}% | {o['sid']}")
lo = [o for o in q if box.get(o["user_id"], 0) < 400]
print(f"\n福箱花费 <$400 的 {len(lo)} 人：节日总花费 中位 ${st.median([tot.get(o['user_id'],0) for o in lo]):,.0f}" if lo else "")
print(f"全部 {len(q)} 人：福箱花费中位 ${st.median([box.get(o['user_id'],0) for o in q]):,.0f} · 节日总花费中位 ${st.median([tot.get(o['user_id'],0) for o in q]):,.0f}")
