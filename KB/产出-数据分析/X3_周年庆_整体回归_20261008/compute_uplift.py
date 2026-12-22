"""节日净拉升（统一口径）：96 服逐日 实际 − 节前趋势外推（log-linear，短基线 08-14~09-03 / 长基线 07-01~07-30+08-14~09-03）。
节前基线期无节日 ⇒ 趋势 = 无节日反事实大盘 = 常规流水反事实。净拉升 = 节日直接流水 − 常规被挤占；节后 10-05~07 低于趋势的部分计为透支成本。
纯计算，读 gt.json 的 daily，写 gt.json 的 uplift。"""
import sys, json, os, math
from datetime import date
OUT = sys.argv[1]; gt = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8")); D = gt["daily"]
for r in D: r["t"] = (date.fromisoformat(r["d"]) - date(2026, 9, 4)).days
BASE = {"短基线 08-14~09-03": [("2026-08-14", "2026-09-03")], "长基线 07-01~07-30+08-14~09-03": [("2026-07-01", "2026-07-30"), ("2026-08-14", "2026-09-03")]}
def fit(rg):
    pts = [(r["t"], math.log(r["rev"])) for r in D if any(a <= r["d"] <= b for a, b in rg)]
    n = len(pts); mx = sum(x for x, _ in pts) / n; my = sum(y for _, y in pts) / n
    b = sum((x - mx) * (y - my) for x, y in pts) / sum((x - mx) ** 2 for x, _ in pts); return my - b * mx, b
FEST = ("2026-09-04", "2026-10-04"); POST = ("2026-10-05", "2026-10-07")
res = {}
for bn, rg in BASE.items():
    a, b = fit(rg)
    fd = [r for r in D if FEST[0] <= r["d"] <= FEST[1]]; pd = [r for r in D if POST[0] <= r["d"] <= POST[1]]
    pred = sum(math.exp(a + b * r["t"]) for r in fd); act = sum(r["rev"] for r in fd); fest = sum(r["fest"] for r in fd); nonfest = act - fest
    ppred = sum(math.exp(a + b * r["t"]) for r in pd); pact = sum(r["rev"] for r in pd)
    res[bn] = {"weekly_change": round(math.exp(b * 7) - 1, 4), "fest_days": len(fd), "actual": round(act), "counterfactual": round(pred), "net_uplift": round(act - pred),
               "fest_direct": round(fest), "crowded_out": round(pred - nonfest), "crowd_ratio": round((pred - nonfest) / fest, 3),
               "post_days": len(pd), "post_actual": round(pact), "post_counterfactual": round(ppred), "post_gap": round(pact - ppred),
               "net_incl_post": round(act - pred + pact - ppred)}
gt["uplift"] = res
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
for k, v in res.items(): print(k, json.dumps(v, ensure_ascii=False))
