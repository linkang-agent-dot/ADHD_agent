"""英雄线（剔节日包）vs 节前趋势：读 h_weekly.json，长基线 07-10~09-03(剔马戏两周) / 短基线 08-14~09-03，log-linear 外推，写 h_trend.json。"""
import json, math, os, sys
D = sys.argv[1]; rows = json.load(open(os.path.join(D, "h_weekly.json"), encoding="utf-8"))
for r in rows: r["d"] = 6 if r["b"] == 4 else 7; r["v"] = (r["hero"] + r["skin"]) / r["d"]
out = {}
for name, sel in [("长基线 07-10~09-03(剔马戏两周)", lambda b: -8 <= b <= -1 and b not in (-5, -4)), ("短基线 08-14~09-03", lambda b: -3 <= b <= -1)]:
    pre = [r for r in rows if sel(r["b"])]; xs = [r["b"] for r in pre]; ys = [math.log(r["v"]) for r in pre]; n = len(xs); mx = sum(xs) / n; my = sum(ys) / n
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs); a = my - b * mx
    segs = []; gap = 0
    for r in rows:
        if 0 <= r["b"] <= 3:
            p = math.exp(a + b * r["b"]); segs.append(round(r["v"] / p - 1, 3)); gap += (r["v"] - p) * 7
    post = [r for r in rows if r["b"] == 4]
    out[name] = {"weekly_change": round(math.exp(b) - 1, 4), "week_diffs": segs, "gap_28d": round(gap),
                 "post_diff": round(post[0]["v"] / math.exp(a + b * 4) - 1, 3) if post else None}
    print(name, out[name])
json.dump(out, open(os.path.join(D, "h_trend.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
