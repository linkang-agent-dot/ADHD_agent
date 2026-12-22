# -*- coding: utf-8 -*-
"""汇总 → gt.json（README 只引用这里的数）。依赖 daily.json / modules_sep.json / newbuyers_oct.json"""
import json, sys
sys.stdout.reconfigure(encoding="utf-8")
from analyze_base import series, segments, med, D
def win(d0, d1, k="a"):
    rows = series(k, d0, d1); act = [r for r in rows if r["payrate"] >= 10]
    return {"days": len(rows), "active": len(act), "pr_med": round(med([r["payrate"] for r in act]), 1),
            "arppu_med": round(med([r["arppu"] for r in act]), 1), "min_pr": round(min(r["payrate"] for r in rows), 1),
            "fest": round(sum(r["fest"] for r in rows)), "total": round(sum(r["total"] for r in rows)),
            "share": round(sum(r["fest"] for r in rows) / sum(r["total"] for r in rows) * 100, 1),
            "payers_med": med([x["payers"] for x in D if d0 <= x["d"] <= d1])}
gt = {}
# 基线复现（07-30 口径：05-27~07-29 共 64 天，两段节日（夏日 / 世界杯+深海）各自中位再取平均）
for k in "ab":
    rows = series(k, "2026-05-27", "2026-07-29")
    segs = [s for s in segments(rows) if s[0]["d"] in ("2026-05-29", "2026-06-26", "2026-06-19")]
    days = [r for s in segs for r in s]
    gt[f"baseline_{k}"] = {"segs": [(s[0]["d"], s[-1]["d"], len(s), round(med([x['payrate'] for x in s]), 1), round(med([x['arppu'] for x in s]), 1)) for s in segs],
        "pr_mean_of_seg_med": round(sum(med([x['payrate'] for x in s]) for s in segs) / len(segs), 2),
        "arppu_mean_of_seg_med": round(sum(med([x['arppu'] for x in s]) for s in segs) / len(segs), 2),
        "pr_pooled_med": round(med([x['payrate'] for x in days]), 1), "arppu_pooled_med": round(med([x['arppu'] for x in days]), 1),
        "gap_ratio": round((1 - len(days) / len(rows)) * 100, 1), "share": round(sum(x['fest'] for x in rows) / sum(x['total'] for x in rows) * 100, 1),
        "payers_med": med([x["payers"] for x in D if "2026-05-27" <= x["d"] <= "2026-07-29"])}
gt["sep_month"] = win("2026-09-01", "2026-09-30"); gt["sep_month_b"] = win("2026-09-01", "2026-09-30", "b")
gt["oct_month"] = win("2026-10-01", "2026-10-31"); gt["oct_month_b"] = win("2026-10-01", "2026-10-31", "b")
gt["oct_hw_only"] = round(sum(float(x["fest_a"]) for x in D if "2026-10-16" <= x["d"] <= "2026-10-31") / gt["oct_month"]["total"] * 100, 1)
gt["anniv"] = win("2026-09-04", "2026-10-05"); gt["anniv_b"] = win("2026-09-04", "2026-10-05", "b")
gt["hw_full_days"] = win("2026-10-16", "2026-11-01"); gt["hw_full_days_b"] = win("2026-10-16", "2026-11-01", "b")
gt["hw_incl_1102"] = win("2026-10-16", "2026-11-02")
gt["anniv_segments"] = [(s[0]["d"], s[-1]["d"], len(s)) for s in segments(series("a", "2026-08-20", "2026-10-15"))]
gt["modules_sep"] = json.load(open("modules_sep.json", encoding="utf-8"))
gt["newbuyers_oct"] = json.load(open("newbuyers_oct.json", encoding="utf-8"))
json.dump(gt, open("gt.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, v in gt.items():
    if k not in ("modules_sep", "newbuyers_oct"): print(k, v)
