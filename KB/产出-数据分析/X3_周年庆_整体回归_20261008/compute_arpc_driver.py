"""ARPC 拉动来源：第一批 96 服，按周（对齐 09-04 08:00）把 ARPC 拆到 dim_iap.iap_type 大类，并列 08-14~08-28 的 Top 礼包。写 gt.json 的 arpc_driver。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]; gt = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8"))
B = "floor(date_diff('second', TIMESTAMP '2026-09-04 08:00:00', o.created_at)/604800.0)"
base = (f"FROM v1090.ods_user_order o LEFT JOIN v1090.dim_iap d ON o.iap_id=d.iap_id WHERE o.pay_status=1 AND o.actual_charge>0 "
        f"AND o.partition_date BETWEEN '2026-07-23' AND '2026-10-08' AND o.created_at >= TIMESTAMP '2026-07-24 08:00:00' AND o.created_at < TIMESTAMP '2026-10-02 08:00:00' {m.SERVER_FILTER}")
pay = {int(float(r["b"])): r["p"] for r in m.query(f"SELECT {B} b, count(distinct o.user_id) p {base} GROUP BY 1")}
cat = m.query(f"SELECT {B} b, COALESCE(d.iap_type,'未知') t, round(sum(o.pay_price),0) rev, count(distinct o.user_id) u {base} GROUP BY 1,2", 2000)
top = m.query(f"""SELECT o.iap_id, max(d.iap_id_name) nm, max(d.iap_type) t, max(d.iap_type2) t2, max(d.iap_price) pr, count(distinct o.user_id) u, round(sum(o.pay_price),0) rev, min(o.created_at) f
 {base} AND o.created_at >= TIMESTAMP '2026-08-14 08:00:00' AND o.created_at < TIMESTAMP '2026-09-04 08:00:00' GROUP BY 1 ORDER BY 7 DESC LIMIT 25""", 50)
gt["arpc_driver"] = {"payers": pay, "cat": cat, "top_0814_0903": top}
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
W = [-6, -5, -4, -3, -2, -1, 0, 1, 2, 3]
lab = {-6: "07-24", -5: "07-31马戏", -4: "08-07马戏", -3: "08-14", -2: "08-21", -1: "08-28", 0: "周年1", 1: "周年2", 2: "周年3", 3: "周年4"}
tab = {}
for r in cat: tab.setdefault(r["t"], {})[int(float(r["b"]))] = r["rev"]
print("大类ARPC | " + " | ".join(lab[w] for w in W))
for t, v in sorted(tab.items(), key=lambda kv: -sum(kv[1].get(w, 0) for w in (-3, -2, -1))):
    print(f"{t} | " + " | ".join(f"{v.get(w,0)/pay[w]:.1f}" for w in W))
print("合计ARPC | " + " | ".join(f"{sum(tab[t].get(w,0) for t in tab)/pay[w]:.1f}" for w in W))
print("付费人数 | " + " | ".join(str(pay[w]) for w in W))
print("\n08-14~09-03 Top礼包:")
for x in top[:20]: print(x["iap_id"], x["nm"], x["t"], x["t2"], x["pr"], x["u"], x["rev"], str(x["f"])[:10])
