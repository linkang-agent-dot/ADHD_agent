"""3735 黑五特惠三期（106150 海妖期 3735001-003 / 106151 英雄期 004-006 / 106152 船只期 007-009）：按包号定每期首末成交作窗口，
算同窗 93 服全游戏付费人数作分母 → gt.json 的 sp3735。另带每档（价位）买家，看哪档在卖。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_blackfriday_daily as m
OUT = sys.argv[1]; gtp = os.path.join(OUT, "gt.json"); gt = json.load(open(gtp, encoding="utf-8"))
V = "o.pay_status=1 AND o.actual_charge > 0"; PD = "'2026-11-12' AND '2026-12-08'"
PER = "CASE WHEN o.iap_id IN ('3735001','3735002','3735003') THEN '海妖期' WHEN o.iap_id IN ('3735004','3735005','3735006') THEN '英雄期' ELSE '船只期' END"
w = m.query(f"""SELECT {PER} per, min(o.created_at) f, max(o.created_at) l, count(distinct o.user_id) u, count(*) n, round(sum(o.pay_price),0) rev,
  count(distinct CASE WHEN k>1 THEN o.user_id END) rep FROM (SELECT o.*, count(*) OVER (PARTITION BY o.user_id, {PER}) k FROM v1090.ods_user_order o
  WHERE {V} AND o.partition_date BETWEEN {PD} {m.SERVER_FILTER} AND o.iap_id LIKE '37350%') o GROUP BY 1""", 50)
vals = ",".join(f"('{r['per']}',TIMESTAMP '{str(r['f'])[:19]}',TIMESTAMP '{str(r['l'])[:19]}')" for r in w)
den = {r["per"]: r["payers"] for r in m.query(f"""SELECT w.per, count(distinct o.user_id) payers FROM (VALUES {vals}) AS w(per, f, l)
  JOIN v1090.ods_user_order o ON o.created_at >= w.f AND o.created_at <= w.l WHERE {V} AND o.partition_date BETWEEN {PD} {m.SERVER_FILTER} GROUP BY 1""", 50)}
tier = m.query(f"""SELECT o.iap_id pid, round(max(o.pay_price),2) price, count(distinct o.user_id) u, round(sum(o.pay_price),0) rev FROM v1090.ods_user_order o
  WHERE {V} AND o.partition_date BETWEEN {PD} {m.SERVER_FILTER} AND o.iap_id LIKE '37350%' GROUP BY 1 ORDER BY 1""", 50)
for r in w:
    r["f"] = str(r["f"])[:16]; r["l"] = str(r["l"])[:16]; r["payers"] = den[r["per"]]
    r["payrate"] = r["u"] / r["payers"]; r["arpu"] = r["rev"] / r["payers"]; r["arppu"] = r["rev"] / r["u"]
gt["sp3735"] = {"period": w, "tier": tier}
json.dump(gt, open(gtp, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
for r in w: print(r["per"], r["f"], r["l"], r["u"], r["rev"], r["payers"], f"{r['payrate']*100:.1f}% ${r['arpu']:.2f} ${r['arppu']:.0f} rep {r['rep']}")
for t in tier: print(t)
