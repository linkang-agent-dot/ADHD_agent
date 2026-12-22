"""池1 头部（开箱线 ≥$585，47 人）回购 / 没回购两组，节前基线 vs 最近两周（含节后）每人每天全游戏花费。写 recent.json。
分组取自 head_compare.json 的 per_user；运行：cd C:/ADHD_agent/skills/x3-festival-monitor && python <本目录>/q_recent.py <本目录>"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]
hc = json.load(open(os.path.join(OUT, "head_compare.json"), encoding="utf-8"))
pu = hc["per_user"]

grp = {"回购": [u for u, v in pu.items() if v.get("box_p2", 0) > 0], "没回购": [u for u, v in pu.items() if not v.get("box_p2", 0) > 0]}
W = {"节前14天 08-21~09-04": ("2026-08-21 08:00:00", "2026-09-04 08:00:00", 14), "池2期 09-21~09-28": ("2026-09-21 08:00:00", "2026-09-28 08:00:00", 7),
     "四期 09-28~10-05": ("2026-09-28 08:00:00", "2026-10-05 08:00:00", 7), "节后 10-05~10-08": ("2026-10-05 08:00:00", "2026-10-08 08:00:00", 3),
     "最近两周 09-24~10-08": ("2026-09-24 08:00:00", "2026-10-08 08:00:00", 14)}
res = {}
for g, ids in grp.items():
    inl = ",".join(f"'{x}'" for x in ids); res[g] = {"n": len(ids)}
    for wn, (a, b, d) in W.items():
        r = m.query(f"""SELECT round(sum(pay_price),0) s, count(distinct user_id) u FROM v1090.ods_user_order WHERE pay_status=1 AND actual_charge>0
          AND partition_date BETWEEN '{a[:10]}' AND '{b[:10]}' AND created_at>=TIMESTAMP '{a}' AND created_at<TIMESTAMP '{b}' AND user_id IN ({inl})""")[0]
        res[g][wn] = {"rev": r["s"] or 0, "payers": r["u"], "per_user_day": round((r["s"] or 0) / len(ids) / d, 1)}
    base = res[g]["节前14天 08-21~09-04"]["per_user_day"]
    for wn in W: res[g][wn]["vs_pre"] = round(res[g][wn]["per_user_day"] / base, 2) if base else None
json.dump(res, open(os.path.join(OUT, "recent.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for g in res:
    print("==", g, res[g]["n"], "人")
    for wn in W: x = res[g][wn]; print(f"  {wn}: 每人每天 ${x['per_user_day']} ({x['vs_pre']}x) 付费人数 {x['payers']} 合计 ${x['rev']}")
