"""ARPC 自身趋势：第一批 96 服（iGame W1 部署单；补批服未开完不看），周 ARPC（流水 ÷ 周去重付费人数）06-05~10-07，
拆节日 / 非节日；用节前无节日周拟合 ARPC 趋势并外推到节日期。写 gt.json 的 arpc_trend。"""
import sys, json, os, math
from datetime import date, timedelta
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]; gt = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8"))
SV = m._ANNIV_SERVERS.split(",")  # 用户 10-08 定：按第一批 96 服（补批服未开完不看）
SF = f"AND TRY_CAST(o.server_id AS INTEGER) IN ({','.join(SV)})"
inl = lambda a: ",".join(f"'{x}'" for x in a)
fest = (f"((o.iap_id IN ({inl(gt['pack_module'])}) AND o.created_at >= TIMESTAMP '2026-09-04 08:00:00' AND o.created_at < TIMESTAMP '2026-10-05 08:00:00') OR "
        f"(o.iap_id IN ({inl(gt['circus_pack_module'])}) AND o.created_at >= TIMESTAMP '2026-07-31 08:00:00' AND o.created_at < TIMESTAMP '2026-08-14 08:00:00'))")
rows = m.query(f"""SELECT floor(date_diff('second', TIMESTAMP '2026-09-04 08:00:00', o.created_at)/604800.0) b, count(distinct o.user_id) payers,
  round(sum(o.pay_price),0) rev, round(sum(CASE WHEN {fest} THEN o.pay_price ELSE 0 END),0) fest
 FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-06-04' AND '2026-10-08'
 AND o.created_at >= TIMESTAMP '2026-06-05 08:00:00' AND o.created_at < TIMESTAMP '2026-10-08 08:00:00' {SF} GROUP BY 1 ORDER BY 1""", 50)
W = []
for r in rows:
    b = int(float(r["b"])); d = 6 if b == 4 else 7
    st = date(2026, 9, 4) + timedelta(days=7 * b)
    kind = "周年" if 0 <= b <= 3 else ("马戏" if b in (-5, -4) else ("世界杯/深海" if -10 <= b <= -7 else ("节后(含3天节日)" if b == 4 else "无节日")))
    W.append({"b": b, "start": st.isoformat(), "days": d, "kind": kind, "payers": r["payers"], "rev": r["rev"], "fest": r["fest"],
              "arpc": r["rev"] / r["payers"] * 7 / d, "arpc_fest": r["fest"] / r["payers"] * 7 / d, "arpc_nonfest": (r["rev"] - r["fest"]) / r["payers"] * 7 / d})
def fit(sel):
    pts = [(x["b"], math.log(x["arpc"])) for x in W if sel(x)]
    n = len(pts); mx = sum(a for a, _ in pts) / n; my = sum(c for _, c in pts) / n
    bb = sum((a - mx) * (c - my) for a, c in pts) / sum((a - mx) ** 2 for a, _ in pts); return my - bb * mx, bb, n
res = {"servers": len(SV), "weeks": W, "fits": {}}
for name, sel in [("节前所有无节日周", lambda x: x["kind"] == "无节日" and x["b"] < 0), ("节前 8 周（含马戏）", lambda x: -8 <= x["b"] <= -1), ("马戏后 3 周", lambda x: -3 <= x["b"] <= -1)]:
    a, bb, n = fit(sel)
    seg = [{"start": x["start"], "act": round(x["arpc"], 1), "pred": round(math.exp(a + bb * x["b"]), 1), "diff": round(x["arpc"] / math.exp(a + bb * x["b"]) - 1, 3)} for x in W if x["b"] >= 0]
    res["fits"][name] = {"n": n, "weekly_change": round(math.exp(bb) - 1, 4), "segs": seg}
gt["arpc_trend"] = res
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print(f"{len(SV)} 服 | 周起始 | 类型 | 付费人数 | ARPC(折7天) | 节日 | 非节日")
for x in W: print(f"  {x['start'][5:]} | {x['kind']} | {x['payers']:,} | ${x['arpc']:.1f} | ${x['arpc_fest']:.1f} | ${x['arpc_nonfest']:.1f}")
for k, v in res["fits"].items():
    print("==", k, f"({v['n']} 周) ARPC 每周 {v['weekly_change']*100:+.1f}%:", " ".join(f"{s['start'][5:]} 实际${s['act']}/趋势${s['pred']}({s['diff']*100:+.0f}%)" for s in v["segs"]))
