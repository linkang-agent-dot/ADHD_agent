"""中断时间序列（ITS）估节日净拉升，带 95% 置信区间 + 安慰剂检验。读 gt.json 的 daily（96 服逐日，07-01~10-07），写 gt.json 的 its。
模型 log(y_t) = a + b·t + 星期几 + 马戏期 + 周年期 + 节后 [+ 海妖斯库拉上新期] [+ 周年期斜率变化]，Newey-West(HAC, 7 阶) 标准误。
y = 大盘流水 / 付费人数 / 非节日流水。效应 % = exp(γ)−1；$ 净拉升 = Σ周年期实际 × (1 − exp(−γ))。"""
import sys, json, os, math
import numpy as np, pandas as pd, statsmodels.api as sm
OUT = sys.argv[1]; gt = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8"))
df = pd.DataFrame(gt["daily"]); df["date"] = pd.to_datetime(df["d"]); df = df.sort_values("date").reset_index(drop=True)
df["t"] = (df["date"] - df["date"].min()).dt.days
df["nonfest"] = df["rev"] - df["fest"]
def win(a, b): return ((df["d"] >= a) & (df["d"] <= b)).astype(int)
df["circus"] = win("2026-07-31", "2026-08-13"); df["anniv"] = win("2026-09-04", "2026-10-04"); df["post"] = win("2026-10-05", "2026-10-07")
df["siren"] = win("2026-08-20", "2026-09-03"); df["anniv_t"] = df["anniv"] * (df["t"] - df.loc[df["anniv"] == 1, "t"].min())
dow = pd.get_dummies(df["date"].dt.dayofweek, prefix="dow", drop_first=True).astype(int)
SPECS = {"M1 基础": ["circus", "anniv", "post"], "M2 +海妖上新期": ["circus", "anniv", "post", "siren"], "M3 +周年期斜率": ["circus", "anniv", "anniv_t", "post", "siren"]}
an = df["anniv"] == 1
res = {"specs": {}}
for y in ("rev", "payers", "nonfest"):
    res["specs"][y] = {}
    for name, cols in SPECS.items():
        X = sm.add_constant(pd.concat([df[["t"] + cols], dow], axis=1)).astype(float)
        m = sm.OLS(np.log(df[y].clip(lower=1)), X).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
        g, se, p = m.params["anniv"], m.bse["anniv"], m.pvalues["anniv"]
        lo, hi = g - 1.96 * se, g + 1.96 * se
        if name.startswith("M3"):  # 斜率模型：用周年期平均效应（截距 + 斜率×平均天数）
            tbar = df.loc[an, "anniv_t"].mean(); cv = m.cov_params()
            g = m.params["anniv"] + m.params["anniv_t"] * tbar
            se = math.sqrt(cv.loc["anniv", "anniv"] + tbar ** 2 * cv.loc["anniv_t", "anniv_t"] + 2 * tbar * cv.loc["anniv", "anniv_t"])
            lo, hi = g - 1.96 * se, g + 1.96 * se; from scipy import stats; p = 2 * (1 - stats.norm.cdf(abs(g / se)))
        act = df.loc[an, y].sum()
        d = {"effect_pct": round(math.exp(g) - 1, 4), "ci_pct": [round(math.exp(lo) - 1, 4), round(math.exp(hi) - 1, 4)], "p": round(float(p), 4),
             "post_pct": round(math.exp(m.params["post"]) - 1, 4), "post_p": round(float(m.pvalues["post"]), 4),
             "trend_weekly": round(math.exp(m.params["t"] * 7) - 1, 4), "r2": round(m.rsquared, 3)}
        if y in ("rev", "nonfest"):
            d["uplift_usd"] = round(act * (1 - math.exp(-g))); d["uplift_ci_usd"] = [round(act * (1 - math.exp(-lo))), round(act * (1 - math.exp(-hi)))]
        res["specs"][y][name] = d
# 安慰剂：只用节前 07-01~09-03，放 31 天假节日（与马戏期重叠部分仍由 circus 吸收），看假效应分布
pre = df[df["d"] <= "2026-09-03"].reset_index(drop=True); dowp = pd.get_dummies(pre["date"].dt.dayofweek, prefix="dow", drop_first=True).astype(int)
fake = []
for s0 in range(0, len(pre) - 31 + 1):
    f = np.zeros(len(pre)); f[s0:s0 + 31] = 1
    X = sm.add_constant(pd.concat([pre[["t", "circus", "siren"]], pd.Series(f, name="fake"), dowp], axis=1)).astype(float)
    mm = sm.OLS(np.log(pre["rev"]), X).fit()
    fake.append(math.exp(mm.params["fake"]) - 1)
real = res["specs"]["rev"]["M2 +海妖上新期"]["effect_pct"]
res["placebo"] = {"n": len(fake), "fake_min": round(min(fake), 4), "fake_max": round(max(fake), 4), "fake_abs_ge_real": sum(1 for x in fake if abs(x) >= abs(real)), "real": real}
gt["its"] = res
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
for y, v in res["specs"].items():
    print("==", y)
    for n, d in v.items():
        print(f"  {n}: 周年效应 {d['effect_pct']*100:+.1f}% [95%CI {d['ci_pct'][0]*100:+.1f}%, {d['ci_pct'][1]*100:+.1f}%] p={d['p']} | 节后 {d['post_pct']*100:+.1f}% p={d['post_p']} | 趋势/周 {d['trend_weekly']*100:+.1f}% R2={d['r2']}" + (f" | 净拉升 ${d['uplift_usd']:,} [{d['uplift_ci_usd'][0]:,}, {d['uplift_ci_usd'][1]:,}]" if 'uplift_usd' in d else ""))
print("安慰剂", res["placebo"])
