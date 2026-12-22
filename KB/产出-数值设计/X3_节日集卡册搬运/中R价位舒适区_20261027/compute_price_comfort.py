r"""X3 各 R 级「单笔价位舒适区」：近 30 天（2026-09-27~10-26，UTC 日）各价位的 买过人数/渗透率/笔数/流水占比。
用途：给节日集卡册 BP 选价位（用户 10-27：只做一个 BP 付费，看中R舒适区）。
口径：pay_status=1 且 actual_charge>0，剔测试 uid 2105947；价位=round(pay_price,2)；全服不限服段；
R 级=2026-09-26 快照（m.rl_join，累充兜底 m.RCLASS）；渗透率分母=该 R 级窗口内付费人数。
运行：cd C:/ADHD_agent/skills/x3-festival-monitor && python <本目录>/compute_price_comfort.py <本目录>"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]
D0, D1, ASOF = "2026-09-27", "2026-10-26", "2026-09-26"
base = f"""SELECT {m.RCLASS} rb, o.user_id uid, round(o.pay_price,2) p, o.pay_price r
  FROM v1090.ods_user_order o LEFT JOIN {m.rl_join(ASOF)} rl ON o.user_id=rl.user_id LEFT JOIN {m.ltv_join(ASOF)} lt ON o.user_id=lt.user_id
  WHERE o.pay_status=1 AND o.actual_charge>0 AND o.user_id<>'2105947' AND o.partition_date BETWEEN '{D0}' AND '{D1}'"""
tot = m.query(f"SELECT rb, count(distinct uid) payers, round(sum(r),0) rev, count(*) orders FROM ({base}) t GROUP BY rb")
pp = m.query(f"SELECT rb, p, count(distinct uid) buyers, count(*) orders, round(sum(r),0) rev FROM ({base}) t GROUP BY rb, p HAVING count(*)>=20 ORDER BY rb, p")
per = m.query(f"""SELECT rb, approx_percentile(n,0.5) med_orders, approx_percentile(s,0.5) med_spend, approx_percentile(s,0.25) p25, approx_percentile(s,0.75) p75
  FROM (SELECT rb, uid, count(*) n, sum(r) s FROM ({base}) t GROUP BY rb, uid) x GROUP BY rb""")
json.dump({"window": [D0, D1], "asof": ASOF, "tot": tot, "price": pp, "per_user": per}, open(os.path.join(OUT, "price_comfort.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print(tot); print(per)
