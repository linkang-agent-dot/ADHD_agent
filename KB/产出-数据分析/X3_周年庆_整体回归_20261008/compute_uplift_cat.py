"""常规流水被挤占按大类拆：96 服逐日按 dim_iap.iap_type 分（节日包剔除），各类各自做节前趋势（短基线 08-14~09-03）外推，算节日 31 天实际 vs 趋势差额。追加 gt.json 的 uplift_cat。"""
import sys, json, os, math
from datetime import date
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]; gt = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8"))
ids = list(gt["pack_module"]); cids = list(gt["circus_pack_module"]); inl = lambda a: ",".join(f"'{x}'" for x in a)
fest = (f"((o.iap_id IN ({inl(ids)}) AND o.created_at >= TIMESTAMP '2026-09-04 08:00:00' AND o.created_at < TIMESTAMP '2026-10-05 08:00:00') OR "
        f"(o.iap_id IN ({inl(cids)}) AND o.created_at >= TIMESTAMP '2026-07-31 08:00:00' AND o.created_at < TIMESTAMP '2026-08-14 08:00:00'))")
CAT = "CASE WHEN d.iap_type IN ('英雄系','英雄皮肤') THEN '英雄线' WHEN d.iap_type='海妖' THEN '海妖' WHEN d.iap_type IN ('船只') THEN '船只' WHEN d.iap_type IN ('相册') THEN '相册' WHEN d.iap_type IN ('综合包') THEN '综合包' ELSE '其他' END"
rows = m.query(f"""SELECT date_format(o.created_at - INTERVAL '8' HOUR, '%Y-%m-%d') dd, {CAT} c, round(sum(o.pay_price),0) rev
 FROM v1090.ods_user_order o LEFT JOIN v1090.dim_iap d ON o.iap_id=d.iap_id WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-08-13' AND '2026-10-06'
 AND o.created_at >= TIMESTAMP '2026-08-14 08:00:00' AND o.created_at < TIMESTAMP '2026-10-05 08:00:00' {m.SERVER_FILTER} AND NOT {fest} GROUP BY 1,2""", 2000)
by = {}
for r in rows: by.setdefault(r["c"], {})[r["dd"]] = r["rev"]
res = {}
for c, s in by.items():
    pts = [((date.fromisoformat(d) - date(2026, 9, 4)).days, math.log(max(v, 1))) for d, v in s.items() if d <= "2026-09-03"]
    n = len(pts); mx = sum(x for x, _ in pts) / n; my = sum(y for _, y in pts) / n
    b = sum((x - mx) * (y - my) for x, y in pts) / sum((x - mx) ** 2 for x, _ in pts); a = my - b * mx
    fd = [(d, v) for d, v in s.items() if "2026-09-04" <= d <= "2026-10-04"]
    act = sum(v for _, v in fd); pred = sum(math.exp(a + b * (date.fromisoformat(d) - date(2026, 9, 4)).days) for d, _ in fd)
    pre_avg = sum(v for d, v in s.items() if d <= "2026-09-03") / 21
    res[c] = {"pre_daily": round(pre_avg), "fest_daily": round(act / 31), "weekly_change": round(math.exp(b * 7) - 1, 3), "actual": round(act), "trend": round(pred), "gap": round(act - pred)}
gt["uplift_cat"] = res
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("大类 | 节前日均 | 节日日均 | 节前周趋势 | 节日31天实际 | 趋势 | 差额")
for c, v in sorted(res.items(), key=lambda kv: kv[1]["gap"]):
    print(f"{c} | ${v['pre_daily']:,} | ${v['fest_daily']:,} | {v['weekly_change']*100:+.1f}% | ${v['actual']:,} | ${v['trend']:,} | ${v['gap']:,}")
print("合计差额", sum(v["gap"] for v in res.values()))
