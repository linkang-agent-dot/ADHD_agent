"""大盘主口径（周年 10-08 用户定，万圣沿用）：102 服清单逐日（UTC 日）DAU / 流水 / 付费人数 / 节日流水 / 海妖流水 → ARPU(流水/DAU)、付费率、ARPPU；
中断时间序列 log(y) = 趋势 + 星期几 + 马戏期 + 周年期 + 周年节后 + 万圣期 + 万圣节后 [+ 海妖上新期(斯库拉 08-20~09-03 / 塞德娜 10-16~10-22)]，Newey-West(7)。
☠ 万圣节后只有 11-07~11-08 两天，节后系数仅参考。写 gt.json 的 daily / arpu。"""
import sys, json, os, math
import numpy as np, pandas as pd, statsmodels.api as sm
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_halloween_daily as m
OUT = sys.argv[1]; gt = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8"))
AN = json.load(open(os.path.join(OUT, "..", "X3_周年庆_整体回归_20261008", "gt.json"), encoding="utf-8"))
inl = lambda a: ",".join(f"'{x}'" for x in a)
hw, an, ci = inl(gt["pack_module"]), inl(AN["pack_module"]), inl(AN["circus_pack_module"])
FEST = (f"((o.iap_id IN ({hw}) AND o.created_at >= TIMESTAMP '2026-10-16 08:00:00' AND o.created_at < TIMESTAMP '2026-11-07 08:00:00') OR "
        f"(o.iap_id IN ({an}) AND o.created_at >= TIMESTAMP '2026-09-04 08:00:00' AND o.created_at < TIMESTAMP '2026-10-05 08:00:00') OR "
        f"(o.iap_id IN ({ci}) AND o.created_at >= TIMESTAMP '2026-07-31 08:00:00' AND o.created_at < TIMESTAMP '2026-08-14 08:00:00'))")
D = "date_format(o.created_at - INTERVAL '8' HOUR, '%Y-%m-%d')"
daily = m.query(f"""SELECT {D} d, count(distinct o.user_id) payers, round(sum(o.pay_price),0) rev, round(sum(CASE WHEN {FEST} THEN o.pay_price ELSE 0 END),0) fest,
  round(sum(CASE WHEN NOT {FEST} AND d.iap_type='海妖' THEN o.pay_price ELSE 0 END),0) siren
  FROM v1090.ods_user_order o LEFT JOIN v1090.dim_iap d ON o.iap_id=d.iap_id
  WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-06-30' AND '2026-11-09'
  AND o.created_at >= TIMESTAMP '2026-07-01 08:00:00' AND o.created_at < TIMESTAMP '2026-11-09 08:00:00' {m.SERVER_FILTER} GROUP BY 1 ORDER BY 1""", 500)
sfl = m.SERVER_FILTER.replace("o.server_id", "l.server_id")
dau = m.query(f"""SELECT date_format(l.created_at - INTERVAL '8' HOUR, '%Y-%m-%d') d, count(distinct l.user_id) dau FROM v1090.ods_user_login l
 WHERE l.partition_date BETWEEN '2026-06-30' AND '2026-11-09' AND l.created_at >= TIMESTAMP '2026-07-01 08:00:00' AND l.created_at < TIMESTAMP '2026-11-09 08:00:00' {sfl}
 GROUP BY 1 ORDER BY 1""", 500)
dd = {r["d"]: r["dau"] for r in dau}
for r in daily: r["dau"] = dd.get(r["d"])
gt["daily"] = daily
df = pd.DataFrame([r for r in daily if r["dau"] and "2026-08-01" <= r["d"] <= "2026-11-08"])
df["date"] = pd.to_datetime(df["d"]); df["t"] = (df["date"] - df["date"].min()).dt.days
df["arpu"] = df["rev"] / df["dau"]; df["payrate"] = df["payers"] / df["dau"]; df["arppu"] = df["rev"] / df["payers"]; df["nonfest"] = (df["rev"] - df["fest"]).clip(lower=1)
def w(a, b): return ((df["d"] >= a) & (df["d"] <= b)).astype(int)
df["circus"] = w("2026-08-01", "2026-08-13"); df["anniv"] = w("2026-09-04", "2026-10-04"); df["apost"] = w("2026-10-05", "2026-10-07")
df["hw"] = w("2026-10-16", "2026-11-06"); df["hpost"] = w("2026-11-07", "2026-11-08")
df["siren"] = w("2026-08-20", "2026-09-03") + w("2026-10-16", "2026-10-22")
dow = pd.get_dummies(df["date"].dt.dayofweek, prefix="dow", drop_first=True).astype(int)
res = {"daily": df[["d", "dau", "rev", "fest", "siren", "payers", "arpu", "payrate", "arppu"]].round(4).to_dict("records"), "its": {}}
for y in ("arpu", "payrate", "arppu", "dau", "rev", "nonfest"):
    res["its"][y] = {}
    for spec, cols in (("基础", ["circus", "anniv", "apost", "hw", "hpost"]), ("+海妖上新期", ["circus", "anniv", "apost", "hw", "hpost", "siren"])):
        X = sm.add_constant(pd.concat([df[["t"] + cols], dow], axis=1)).astype(float)
        mm = sm.OLS(np.log(df[y]), X).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
        o = {"trend_weekly": round(math.exp(mm.params["t"] * 7) - 1, 4), "r2": round(mm.rsquared, 3)}
        for k in ("circus", "anniv", "apost", "hw", "hpost"):
            b, se = mm.params[k], mm.bse[k]
            o[k] = {"eff": round(math.exp(b) - 1, 4), "ci": [round(math.exp(b - 1.96 * se) - 1, 4), round(math.exp(b + 1.96 * se) - 1, 4)], "p": round(float(mm.pvalues[k]), 4)}
        if y in ("rev", "nonfest"):
            g = mm.params["hw"]; act = df.loc[df["hw"] == 1, y].sum(); o["hw_uplift_usd"] = round(act * (1 - math.exp(-g)))
        res["its"][y][spec] = o
df["wk"] = ((df["date"] - pd.Timestamp("2026-10-16")).dt.days // 7)
wk = df.groupby("wk").agg(start=("d", "min"), days=("d", "count"), dau=("dau", "mean"), rev=("rev", "sum"), fest=("fest", "sum"), payers=("payers", "mean")).reset_index()
wk["arpu"] = wk["rev"] / wk["days"] / wk["dau"]; wk["payrate"] = wk["payers"] / wk["dau"]; wk["arppu"] = wk["rev"] / wk["days"] / wk["payers"]
res["weekly"] = wk.round(4).to_dict("records")
gt["arpu"] = res
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("周起 | 天 | 日均DAU | 流水 | 节日 | ARPU | 付费率 | ARPPU")
for r in res["weekly"]: print(f"{r['start'][5:]} | {r['days']} | {r['dau']:,.0f} | {r['rev']:,.0f} | {r['fest']:,.0f} | ${r['arpu']:.3f} | {r['payrate']*100:.2f}% | ${r['arppu']:.1f}")
for y, v in res["its"].items():
    for sp, o in v.items():
        print(f"{y} {sp}: 趋势/周 {o['trend_weekly']*100:+.1f}% | 周年 {o['anniv']['eff']*100:+.1f}% p={o['anniv']['p']} | 万圣 {o['hw']['eff']*100:+.1f}% [{o['hw']['ci'][0]*100:+.0f}%,{o['hw']['ci'][1]*100:+.0f}%] p={o['hw']['p']} | 万圣节后 {o['hpost']['eff']*100:+.1f}% p={o['hpost']['p']}" + (f" | 万圣净拉升 ${o['hw_uplift_usd']:,}" if 'hw_uplift_usd' in o else ""))
