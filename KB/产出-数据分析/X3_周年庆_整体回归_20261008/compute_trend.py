"""节前趋势外推：用 gt.json 的 daily，按无节日日子做 log-linear 拟合（短基线 08-14~09-03 为主，长基线 07-01~07-30+08-14~09-03 作稳健性），
外推到节日期 / 节后，算实际 vs 趋势。追加 gt.json 的 trend。纯计算不查数。"""
import sys, json, os, math
from datetime import date
OUT = sys.argv[1]; gt = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8")); D = gt["daily"]
for r in D: r["t"] = (date.fromisoformat(r["d"]) - date(2026, 9, 4)).days
SEGS = [("08-28~09-03 节前一周", "2026-08-28", "2026-09-03"), ("09-04~09-10 周年1", "2026-09-04", "2026-09-10"), ("09-11~09-17 周年2", "2026-09-11", "2026-09-17"),
        ("09-18~09-24 周年3", "2026-09-18", "2026-09-24"), ("09-25~10-01 周年4", "2026-09-25", "2026-10-01"), ("10-02~10-04 周年末3天", "2026-10-02", "2026-10-04"), ("10-05~10-07 节后3天", "2026-10-05", "2026-10-07")]
BASE = {"short": [("2026-08-14", "2026-09-03")], "long": [("2026-07-01", "2026-07-30"), ("2026-08-14", "2026-09-03")]}
def fit(k, rg):
    pts = [(r["t"], math.log(r[k])) for r in D if any(a <= r["d"] <= b for a, b in rg)]
    n = len(pts); mx = sum(x for x, _ in pts) / n; my = sum(y for _, y in pts) / n
    b = sum((x - mx) * (y - my) for x, y in pts) / sum((x - mx) ** 2 for x, _ in pts); return my - b * mx, b
res = {}
for bn, rg in BASE.items():
    res[bn] = {}
    for k in ("rev", "payers"):
        a, b = fit(k, rg); seg = []
        for n, s, e in SEGS:
            xs = [r for r in D if s <= r["d"] <= e]
            act = sum(r[k] for r in xs) / len(xs); pred = sum(math.exp(a + b * r["t"]) for r in xs) / len(xs)
            seg.append({"seg": n, "act": round(act, 1), "pred": round(pred, 1), "diff": round(act / pred - 1, 4)})
        res[bn][k] = {"weekly_change": round(math.exp(b * 7) - 1, 4), "segs": seg}
segavg = []
for n, s, e in [("07-01~07-30 无节日", "2026-07-01", "2026-07-30"), ("07-31~08-13 马戏", "2026-07-31", "2026-08-13"), ("08-14~08-20", "2026-08-14", "2026-08-20"),
                ("08-21~08-27", "2026-08-21", "2026-08-27")] + SEGS:
    xs = [r for r in D if s <= r["d"] <= e]
    rv = sum(r["rev"] for r in xs) / len(xs); py = sum(r["payers"] for r in xs) / len(xs); fe = sum(r["fest"] for r in xs) / len(xs)
    segavg.append({"seg": n, "rev": round(rv), "payers": round(py), "arpu": round(rv / py, 1), "fest": round(fe), "nonfest": round(rv - fe)})
gt["trend"] = {"fits": res, "segavg": segavg}
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print(json.dumps(res["short"], ensure_ascii=False)[:400])
