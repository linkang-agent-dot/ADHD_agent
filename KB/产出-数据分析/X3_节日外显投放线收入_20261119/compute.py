# -*- coding: utf-8 -*-
"""X3 近三节日（周年 / 万圣 / 黑五）按「外显投放线」拆收入 → gt.json（报告只读它）。
口径见同目录 口径统一.md。运行：cd C:/ADHD_agent/skills/x3-festival-monitor && python -X utf8 <本目录>/compute.py <本目录>
付费件归模块：周年 / 万圣 直接用两份 FINAL 整体回归 gt.json 的 pack_module（已剔非节日包、已补漏圈）；黑五用日报 load_festival_packs()（df 当前）。
"""
import sys, json, os, importlib
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
OUT = sys.argv[1]
KB = r"C:/ADHD_agent/KB/产出-数据分析/"

# 模块 → 投放线：唯一真源在日报通用模块 _placement_line.LINE（报告与日报共用一份，改归线只改那里）
from _placement_line import LINE
FEST = {
    "周年": dict(mod="x3_anniversary_daily", gt="X3_周年庆_整体回归_20261008", H0="2026-09-04 08:00:00", H1="2026-10-05 08:00:00", p0="2026-09-03", p1="2026-10-06"),
    "万圣": dict(mod="x3_halloween_daily", gt="X3_万圣_整体回归_20261109", H0="2026-10-16 08:00:00", H1="2026-11-07 08:00:00", p0="2026-10-15", p1="2026-11-08"),
    "黑五": dict(mod="x3_blackfriday_daily", gt=None, H0="2026-11-13 08:00:00", H1="2026-11-19 08:00:00", p0="2026-11-12", p1="2026-11-20"),
}
SAME_DAYS = 6   # 黑五截至 11-19 08:00 = 开场 6 天；三期同天数对比
import datetime as dt
def plus(ts, d): return (dt.datetime.strptime(ts, "%Y-%m-%d %H:%M:%S") + dt.timedelta(days=d)).strftime("%Y-%m-%d %H:%M:%S")

gt = {"line_map": LINE, "fest": {}}
for name, f in FEST.items():
    m = importlib.import_module(f["mod"])
    if f["gt"]:
        mod = json.load(open(KB + f["gt"] + "/gt.json", encoding="utf-8"))["pack_module"]
    else:
        _, mod = m.load_festival_packs()
    unl = sorted({v for v in mod.values() if v not in LINE})
    case = "CASE o.iap_id " + " ".join(f"WHEN '{k}' THEN '{LINE.get(v, '未归线:' + v)}'" for k, v in mod.items()) + " END"
    res = {"n_packs": len(mod), "unlined_modules": unl, "server_filter": m.SERVER_FILTER[:80] + "…", "n_servers": getattr(m, "N_SERVERS", None)}
    for tag, H1 in (("full", f["H1"]), ("d6", plus(f["H0"], SAME_DAYS))):
        H1 = min(H1, f["H1"]) if tag == "d6" else H1
        base = (f"FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.actual_charge > 0 AND o.partition_date BETWEEN '{f['p0']}' AND '{f['p1']}' "
                f"AND o.created_at >= TIMESTAMP '{f['H0']}' AND o.created_at < TIMESTAMP '{H1}' {m.SERVER_FILTER}")
        tot = m.query(f"SELECT count(distinct o.user_id) payers, round(sum(o.pay_price),0) rev, max(o.created_at) last_ts {base}", 10)
        lines = m.query(f"SELECT ln, count(distinct uid) u, count(*) n, round(sum(r),0) rev FROM (SELECT {case} ln, o.user_id uid, o.pay_price r {base}) t "
                        f"WHERE ln IS NOT NULL GROUP BY ln ORDER BY rev DESC", 200)
        fest_u = m.query(f"SELECT count(distinct uid) u, round(sum(r),0) rev FROM (SELECT {case} ln, o.user_id uid, o.pay_price r {base}) t WHERE ln IS NOT NULL", 10)
        assert len(lines) < 200
        if tag == "full":   # 各线自身窗口（首单~末单）及该窗总付费人数，给晚开 / 早关的线算自窗 ARPU
            win = m.query(f"SELECT ln, min(ts) t0, max(ts) t1 FROM (SELECT {case} ln, o.created_at ts {base}) t WHERE ln IS NOT NULL GROUP BY ln", 200)
            for w in win:
                pw = m.query(f"SELECT count(distinct o.user_id) payers FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.actual_charge > 0 "
                             f"AND o.partition_date BETWEEN '{f['p0']}' AND '{f['p1']}' AND o.created_at >= TIMESTAMP '{str(w['t0'])[:19]}' "
                             f"AND o.created_at <= TIMESTAMP '{str(w['t1'])[:19]}' {m.SERVER_FILTER}", 10)
                row = next(l for l in lines if l["ln"] == w["ln"]); row.update(own_t0=str(w["t0"])[:16], own_t1=str(w["t1"])[:16], own_payers=pw[0]["payers"])
        res[tag] = {"window": [f["H0"], H1], "total": tot[0], "fest": fest_u[0], "lines": lines}
        print(name, tag, tot[0], fest_u[0], len(lines))
    gt["fest"][name] = res
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("unlined:", {k: v["unlined_modules"] for k, v in gt["fest"].items()})
