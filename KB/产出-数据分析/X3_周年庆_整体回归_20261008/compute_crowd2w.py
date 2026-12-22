"""挤压（对比节前两周）：第一批 96 服，节前两周（08-21~09-04）vs 周年四周，非节日包按 dim_iap.iap_type 大类的 ARPC（÷ 周去重付费人数），差额 = 每个付费玩家每周被挤掉的钱。写 gt.json 的 crowd2w。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]; gt = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8"))
ids = ",".join(f"'{x}'" for x in gt["pack_module"])
B = "floor(date_diff('second', TIMESTAMP '2026-09-04 08:00:00', o.created_at)/604800.0)"
base = (f"FROM v1090.ods_user_order o LEFT JOIN v1090.dim_iap d ON o.iap_id=d.iap_id WHERE o.pay_status=1 AND o.actual_charge>0 "
        f"AND o.partition_date BETWEEN '2026-08-20' AND '2026-10-06' AND o.created_at >= TIMESTAMP '2026-08-21 08:00:00' AND o.created_at < TIMESTAMP '2026-10-02 08:00:00' {m.SERVER_FILTER}")
pay = {int(float(r["b"])): r["p"] for r in m.query(f"SELECT {B} b, count(distinct o.user_id) p {base} GROUP BY 1")}
cat = m.query(f"""SELECT {B} b, CASE WHEN o.iap_id IN ({ids}) THEN '★节日包' ELSE COALESCE(d.iap_type,'未知') END t, round(sum(o.pay_price),0) rev {base} GROUP BY 1,2""", 500)
tab = {}
for r in cat: tab.setdefault(r["t"], {})[int(float(r["b"]))] = r["rev"]
out = {}
for t, v in tab.items():
    pre = sum(v.get(w, 0) / pay[w] for w in (-2, -1)) / 2; fe = sum(v.get(w, 0) / pay[w] for w in (0, 1, 2, 3)) / 4
    out[t] = {"pre": round(pre, 2), "fest": round(fe, 2), "diff": round(fe - pre, 2), "weeks": [round(v.get(w, 0) / pay[w], 2) for w in (0, 1, 2, 3)]}
gt["crowd2w"] = out
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("大类 | 节前两周ARPC | 周年四周平均 | 差额 | 周年各周")
for t, v in sorted(out.items(), key=lambda kv: kv[1]["diff"]):
    print(f"{t} | ${v['pre']:.1f} | ${v['fest']:.1f} | {v['diff']:+.1f} | " + " / ".join(f"{x:.1f}" for x in v["weeks"]))
nf = [v for t, v in out.items() if t != "★节日包"]
print("非节日合计", round(sum(v["pre"] for v in nf), 1), "->", round(sum(v["fest"] for v in nf), 1), round(sum(v["diff"] for v in nf), 1), "| 节日包", out["★节日包"]["fest"])
