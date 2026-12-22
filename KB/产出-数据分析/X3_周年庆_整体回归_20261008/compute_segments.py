"""大盘分段衰减：96 服逐日 05-01~10-07，按节日日历切段，每段 log(流水)/log(付费人数) ~ t + 星期几 回归求每周变化率（段内斜率），并给日均水平。写 gt.json 的 segments。"""
import sys, json, os, math
import numpy as np, pandas as pd, statsmodels.api as sm
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]; gt = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8"))
rows = m.query(f"""SELECT date_format(o.created_at - INTERVAL '8' HOUR, '%Y-%m-%d') d, round(sum(o.pay_price),0) rev, count(distinct o.user_id) payers
 FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-04-30' AND '2026-10-08'
 AND o.created_at >= TIMESTAMP '2026-05-01 08:00:00' AND o.created_at < TIMESTAMP '2026-10-08 08:00:00' {m.SERVER_FILTER} GROUP BY 1 ORDER BY 1""", 500)
df = pd.DataFrame(rows); df["date"] = pd.to_datetime(df["d"]); df["t"] = (df["date"] - df["date"].min()).dt.days
SEG = json.loads(sys.argv[2])
out = []
for name, a, b, kind in SEG:
    x = df[(df["d"] >= a) & (df["d"] <= b)].copy()
    if len(x) < 7: continue
    dow = pd.get_dummies(x["date"].dt.dayofweek, prefix="dow", drop_first=True).astype(int)
    r = {"seg": name, "kind": kind, "from": a, "to": b, "days": len(x), "rev_daily": round(x["rev"].mean()), "payers_daily": round(x["payers"].mean())}
    for y in ("rev", "payers"):
        X = sm.add_constant(pd.concat([x[["t"]], dow], axis=1)).astype(float)
        mm = sm.OLS(np.log(x[y].values), X.values).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
        bb, se = mm.params[1], mm.bse[1]
        r[f"{y}_wk"] = round(math.exp(bb * 7) - 1, 4); r[f"{y}_wk_ci"] = [round(math.exp((bb - 1.96 * se) * 7) - 1, 4), round(math.exp((bb + 1.96 * se) * 7) - 1, 4)]
    out.append(r)
gt["segments"] = {"daily_may": rows, "segs": out}
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("段 | 类型 | 天 | 日均流水 | 日均付费人数 | 流水每周变化 [CI] | 付费人数每周变化 [CI]")
for r in out:
    print(f"{r['seg']} | {r['kind']} | {r['days']} | ${r['rev_daily']:,} | {r['payers_daily']:,} | {r['rev_wk']*100:+.1f}% [{r['rev_wk_ci'][0]*100:+.0f}%,{r['rev_wk_ci'][1]*100:+.0f}%] | {r['payers_wk']*100:+.1f}% [{r['payers_wk_ci'][0]*100:+.0f}%,{r['payers_wk_ci'][1]*100:+.0f}%]")
