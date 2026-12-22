"""挤压（对比节前两周）：万圣 102 服清单，节前两周（10-02 15:46~10-16 15:46）vs 万圣三周，按 dim_iap.iap_type 大类的 ARPC（÷ 周去重付费人数）。
☠ 节前 W-2 含周年尾巴（10-02~10-05 08:00），周年节日包单列「☆周年节日包」；另给只用 W-1（纯空窗 10-09~10-16）的基线做稳健性。
同期非节日上新单列：海妖塞德娜（iap_type=海妖）、海誓之约（130190-130194）。写 gt.json 的 crowd2w。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_halloween_daily as m
OUT = sys.argv[1]; gt = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8"))
AN = json.load(open(os.path.join(OUT, "..", "X3_周年庆_整体回归_20261008", "gt.json"), encoding="utf-8"))
inl = lambda a: ",".join(f"'{x}'" for x in a)
ids, aids = inl(gt["pack_module"]), inl(AN["pack_module"])
D0 = m.LAUNCH_TS
B = f"floor(date_diff('second', TIMESTAMP '{D0}', o.created_at)/604800.0)"
base = (f"FROM v1090.ods_user_order o LEFT JOIN v1090.dim_iap d ON o.iap_id=d.iap_id WHERE o.pay_status=1 AND o.actual_charge>0 "
        f"AND o.partition_date BETWEEN '2026-10-01' AND '2026-11-08' AND o.created_at >= TIMESTAMP '{D0}' - INTERVAL '14' DAY "
        f"AND o.created_at < TIMESTAMP '{D0}' + INTERVAL '21' DAY {m.SERVER_FILTER}")
pay = {int(float(r["b"])): r["p"] for r in m.query(f"SELECT {B} b, count(distinct o.user_id) p {base} GROUP BY 1")}
cat = m.query(f"""SELECT {B} b, CASE WHEN o.iap_id IN ({ids}) THEN '★万圣节日包' WHEN o.iap_id IN ({aids}) AND o.created_at < TIMESTAMP '2026-10-05 08:00:00' THEN '☆周年节日包'
  WHEN o.iap_id IN ('130190','130191','130192','130193','130194') THEN '海誓之约(10-30上新)' ELSE COALESCE(d.iap_type,'未知') END t,
  round(sum(o.pay_price),0) rev {base} GROUP BY 1,2""", 500)
tab = {}
for r in cat: tab.setdefault(r["t"], {})[int(float(r["b"]))] = r["rev"]
out = {"payers_week": pay, "cats": {}}
for t, v in tab.items():
    pw = [v.get(w, 0) / pay[w] for w in (-2, -1)]; fw = [v.get(w, 0) / pay[w] for w in (0, 1, 2)]
    out["cats"][t] = {"pre": round(sum(pw) / 2, 2), "pre1": round(pw[1], 2), "fest": round(sum(fw) / 3, 2), "diff": round(sum(fw) / 3 - sum(pw) / 2, 2),
                      "diff1": round(sum(fw) / 3 - pw[1], 2), "pre_weeks": [round(x, 2) for x in pw], "weeks": [round(x, 2) for x in fw]}
gt["crowd2w"] = out
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("周付费人数", pay)
print("大类 | 节前W-2 / W-1 | 万圣三周平均 | 差(vs两周) | 差(vs W-1) | 各周")
for t, v in sorted(out["cats"].items(), key=lambda kv: kv[1]["diff"]):
    print(f"{t} | {v['pre_weeks']} | ${v['fest']:.1f} | {v['diff']:+.1f} | {v['diff1']:+.1f} | {v['weeks']}")
