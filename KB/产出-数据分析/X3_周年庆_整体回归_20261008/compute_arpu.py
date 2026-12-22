"""96 服近两个月 ARPU 走势：逐日 DAU(ods_user_login 去重) / 流水 / 付费人数 → ARPU(流水/DAU)、付费率(付费人数/DAU)、ARPPU。
再对 log(ARPU)、log(付费率)、log(ARPPU) 做中断时间序列（趋势 + 星期几 + 马戏期 + 周年期 + 节后，Newey-West 7 阶）。写 gt.json 的 arpu。"""
import sys, json, os, math
import numpy as np, pandas as pd, statsmodels.api as sm
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]; gt = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8"))
sfl = m.SERVER_FILTER.replace("o.server_id", "l.server_id")
dau = m.query(f"""SELECT date_format(l.created_at - INTERVAL '8' HOUR, '%Y-%m-%d') d, count(distinct l.user_id) dau FROM v1090.ods_user_login l
 WHERE l.partition_date BETWEEN '2026-07-31' AND '2026-10-08' AND l.created_at >= TIMESTAMP '2026-08-01 08:00:00' AND l.created_at < TIMESTAMP '2026-10-08 08:00:00' {sfl}
 GROUP BY 1 ORDER BY 1""", 200)
dd = {r["d"]: r["dau"] for r in dau}
rows = [dict(r, dau=dd.get(r["d"])) for r in gt["daily"] if "2026-08-01" <= r["d"] <= "2026-10-07" and dd.get(r["d"])]
df = pd.DataFrame(rows); df["date"] = pd.to_datetime(df["d"]); df["t"] = (df["date"] - df["date"].min()).dt.days
df["arpu"] = df["rev"] / df["dau"]; df["payrate"] = df["payers"] / df["dau"]; df["arppu"] = df["rev"] / df["payers"]
def w(a, b): return ((df["d"] >= a) & (df["d"] <= b)).astype(int)
df["circus"] = w("2026-08-01", "2026-08-13"); df["anniv"] = w("2026-09-04", "2026-10-04"); df["post"] = w("2026-10-05", "2026-10-07"); df["siren"] = w("2026-08-20", "2026-09-03")
dow = pd.get_dummies(df["date"].dt.dayofweek, prefix="dow", drop_first=True).astype(int)
res = {"daily": df[["d", "dau", "rev", "payers", "arpu", "payrate", "arppu"]].round(4).to_dict("records"), "its": {}}
for y in ("arpu", "payrate", "arppu", "dau"):
    res["its"][y] = {}
    for spec, cols in (("基础", ["circus", "anniv", "post"]), ("+海妖上新期", ["circus", "anniv", "post", "siren"])):
        X = sm.add_constant(pd.concat([df[["t"] + cols], dow], axis=1)).astype(float)
        mm = sm.OLS(np.log(df[y]), X).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
        o = {"trend_weekly": round(math.exp(mm.params["t"] * 7) - 1, 4)}
        for k in ("circus", "anniv", "post"):
            b, se = mm.params[k], mm.bse[k]
            o[k] = {"eff": round(math.exp(b) - 1, 4), "ci": [round(math.exp(b - 1.96 * se) - 1, 4), round(math.exp(b + 1.96 * se) - 1, 4)], "p": round(float(mm.pvalues[k]), 4)}
        res["its"][y][spec] = o
# 周均
df["wk"] = ((df["date"] - pd.Timestamp("2026-09-04")).dt.days // 7)
wk = df.groupby("wk").agg(start=("d", "min"), days=("d", "count"), dau=("dau", "mean"), rev=("rev", "sum"), payers=("payers", "mean")).reset_index()
wk["arpu"] = wk["rev"] / wk["days"] / wk["dau"]; wk["payrate"] = wk["payers"] / wk["dau"]; wk["arppu"] = wk["rev"] / wk["days"] / wk["payers"]
res["weekly"] = wk.round(4).to_dict("records")
gt["arpu"] = res
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("周起 | 天 | 日均DAU | ARPU(流水/DAU) | 付费率 | ARPPU")
for r in res["weekly"]: print(f"{r['start'][5:]} | {r['days']} | {r['dau']:,.0f} | ${r['arpu']:.3f} | {r['payrate']*100:.2f}% | ${r['arppu']:.1f}")
nm = {"arpu": "ARPU", "payrate": "付费率", "arppu": "ARPPU", "dau": "DAU"}
for y, v in res["its"].items():
    for sp, o in v.items():
        print(f"{nm[y]} {sp}: 趋势/周 {o['trend_weekly']*100:+.1f}% | 马戏 {o['circus']['eff']*100:+.1f}% p={o['circus']['p']} | 周年 {o['anniv']['eff']*100:+.1f}% [{o['anniv']['ci'][0]*100:+.0f}%,{o['anniv']['ci'][1]*100:+.0f}%] p={o['anniv']['p']} | 节后 {o['post']['eff']*100:+.1f}% p={o['post']['p']}")
