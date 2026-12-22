"""付费玩家 ARPU（核心指标，用户 10-08 定）：96 服按 7 天块（对齐 09-04 08:00），流水 ÷ 该周去重付费人数，拆 总 / 节日 / 非节日；另给周 DAU 去重与 付费率。08-01~10-07。写 gt.json 的 payer_arpu。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]; gt = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8"))
inl = lambda a: ",".join(f"'{x}'" for x in a)
fest = (f"((o.iap_id IN ({inl(gt['pack_module'])}) AND o.created_at >= TIMESTAMP '2026-09-04 08:00:00' AND o.created_at < TIMESTAMP '2026-10-05 08:00:00') OR "
        f"(o.iap_id IN ({inl(gt['circus_pack_module'])}) AND o.created_at >= TIMESTAMP '2026-07-31 08:00:00' AND o.created_at < TIMESTAMP '2026-08-14 08:00:00'))")
B = "floor(date_diff('second', TIMESTAMP '2026-09-04 08:00:00', {c})/604800.0)"
rows = m.query(f"""SELECT {B.format(c='o.created_at')} b, count(distinct o.user_id) payers, round(sum(o.pay_price),0) rev,
  round(sum(CASE WHEN {fest} THEN o.pay_price ELSE 0 END),0) fest, count(distinct CASE WHEN {fest} THEN o.user_id END) fbuyers
 FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-07-24' AND '2026-10-08'
 AND o.created_at >= TIMESTAMP '2026-07-24 08:00:00' AND o.created_at < TIMESTAMP '2026-10-08 08:00:00' {m.SERVER_FILTER} GROUP BY 1 ORDER BY 1""", 50)
sfl = m.SERVER_FILTER.replace("o.server_id", "l.server_id")
dau = {int(float(r["b"])): r["wau"] for r in m.query(f"""SELECT {B.format(c='l.created_at')} b, count(distinct l.user_id) wau FROM v1090.ods_user_login l
 WHERE l.partition_date BETWEEN '2026-07-24' AND '2026-10-08' AND l.created_at >= TIMESTAMP '2026-07-24 08:00:00' AND l.created_at < TIMESTAMP '2026-10-08 08:00:00' {sfl} GROUP BY 1""", 50)}
from datetime import date, timedelta
out = []
for r in rows:
    b = int(float(r["b"])); st = date(2026, 9, 4) + timedelta(days=7 * b); d = 6 if b == 4 else 7
    out.append({"b": b, "start": st.isoformat(), "days": d, "payers": r["payers"], "wau": dau.get(b), "rev": r["rev"], "fest": r["fest"], "fbuyers": r["fbuyers"],
                "payer_arpu": round(r["rev"] / r["payers"], 2), "payer_arpu_fest": round(r["fest"] / r["payers"], 2), "payer_arpu_nonfest": round((r["rev"] - r["fest"]) / r["payers"], 2),
                "payrate_wau": round(r["payers"] / dau[b], 4) if dau.get(b) else None, "arpu_wau": round(r["rev"] / dau[b], 3) if dau.get(b) else None})
gt["payer_arpu"] = out
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("周起 | 天 | 周活跃 | 付费人数 | 付费率 | 付费玩家ARPU(总) | 其中节日 | 其中非节日 | ARPU(÷周活跃)")
for x in out:
    print(f"{x['start'][5:]} | {x['days']} | {x['wau']:,} | {x['payers']:,} | {x['payrate_wau']*100:.1f}% | ${x['payer_arpu']:.1f} | ${x['payer_arpu_fest']:.1f} | ${x['payer_arpu_nonfest']:.1f} | ${x['arpu_wau']:.2f}")
