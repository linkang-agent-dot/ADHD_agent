"""池1 头部两组（回购 27 / 没回购 20）07-03~10-08 每 7 天块（对齐 09-04 08:00）全游戏花费 + 节日（周年/马戏白名单）+ 付费人数。写 long.json。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]
pu = json.load(open(os.path.join(OUT, "head_compare.json"), encoding="utf-8"))["per_user"]
gt = json.load(open(os.path.join(OUT, "..", "gt.json"), encoding="utf-8"))
inl = lambda a: ",".join(f"'{x}'" for x in a)
fest = (f"((o.iap_id IN ({inl(gt['pack_module'])}) AND o.created_at >= TIMESTAMP '2026-09-04 08:00:00' AND o.created_at < TIMESTAMP '2026-10-05 08:00:00') OR "
        f"(o.iap_id IN ({inl(gt['circus_pack_module'])}) AND o.created_at >= TIMESTAMP '2026-07-31 08:00:00' AND o.created_at < TIMESTAMP '2026-08-14 08:00:00'))")
res = {}
for g, ids in {"回购": [u for u, v in pu.items() if v.get("box_p2", 0) > 0], "没回购": [u for u, v in pu.items() if not v.get("box_p2", 0) > 0]}.items():
    rows = m.query(f"""SELECT floor(date_diff('second', TIMESTAMP '2026-09-04 08:00:00', o.created_at)/604800.0) b, count(distinct o.user_id) u,
      round(sum(o.pay_price),0) rev, round(sum(CASE WHEN {fest} THEN o.pay_price ELSE 0 END),0) fest
      FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-07-02' AND '2026-10-08'
      AND o.created_at >= TIMESTAMP '2026-07-03 08:00:00' AND o.created_at < TIMESTAMP '2026-10-08 08:00:00' AND o.user_id IN ({inl(ids)}) GROUP BY 1 ORDER BY 1""", 100)
    for r in rows: r["b"] = int(float(r["b"]))
    res[g] = {"n": len(ids), "blocks": rows}
json.dump(res, open(os.path.join(OUT, "long.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from datetime import date, timedelta
for g, v in res.items():
    print("==", g, v["n"], "人 | 块起始 | 在付费人数 | 每人每天总花费 | 其中节日 | 非节日")
    for r in v["blocks"]:
        st = date(2026, 9, 4) + timedelta(days=7 * r["b"]); d = 6 if r["b"] == 4 else 7  # 最后一块 10-02~10-08 08:00 = 6 天
        print(f"  {st.isoformat()[5:]} | {r['u']} | ${r['rev']/v['n']/d:.0f} | ${r['fest']/v['n']/d:.0f} | ${(r['rev']-r['fest'])/v['n']/d:.0f}")
