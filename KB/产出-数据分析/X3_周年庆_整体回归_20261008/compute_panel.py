"""服×日面板：剥离服龄曲线后估节日效应（96 服，05-01~10-07）。
log(1+流水_{s,d}) / log(1+付费人数_{s,d}) ~ 服固定效应 + 服龄周数分箱 + 星期几 + 各节日期虚拟变量（夏日/世界杯深海/马戏/周年/节后），按服聚类标准误。
开服日 = 该服首笔订单日期（数仓可查最早）。写 gt.json 的 panel。"""
import sys, json, os, math
import numpy as np, pandas as pd, statsmodels.formula.api as smf
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]; gt = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8"))
opn = m.query(f"""SELECT TRY_CAST(o.server_id AS INTEGER) s, min(o.created_at) f FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.partition_date >= '2025-06-01' {m.SERVER_FILTER} GROUP BY 1""", 500)
rows = m.query(f"""SELECT TRY_CAST(o.server_id AS INTEGER) s, date_format(o.created_at - INTERVAL '8' HOUR, '%Y-%m-%d') d, round(sum(o.pay_price),2) rev, count(distinct o.user_id) payers
 FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-04-30' AND '2026-10-08'
 AND o.created_at >= TIMESTAMP '2026-05-01 08:00:00' AND o.created_at < TIMESTAMP '2026-10-08 08:00:00' {m.SERVER_FILTER} GROUP BY 1,2""", 30000)
assert len(rows) < 30000
op = {int(r["s"]): pd.Timestamp(str(r["f"])[:10]) for r in opn}
df = pd.DataFrame(rows); df["date"] = pd.to_datetime(df["d"]); df = df.drop(columns=["d"]); df["s"] = df["s"].astype(int); df["rev"] = df["rev"].astype(float); df["payers"] = df["payers"].astype(int)
# 补零：服在某天无订单 = 0
full = pd.MultiIndex.from_product([df["s"].unique(), pd.date_range("2026-05-01", "2026-10-07")], names=["s", "date"])
df = df.set_index(["s", "date"]).reindex(full, fill_value=0).reset_index()
df["open"] = df["s"].map(op); df = df[df["date"] >= df["open"]].copy()
df["age_wk"] = ((df["date"] - df["open"]).dt.days // 7).clip(upper=40).astype(int)
df["dow"] = df["date"].dt.dayofweek
def w(a, b): return ((df["date"] >= a) & (df["date"] <= b)).astype(int)
df["f_summer"] = w("2026-05-29", "2026-06-11"); df["f_wc"] = w("2026-06-26", "2026-07-19"); df["f_circus"] = w("2026-07-31", "2026-08-13")
df["f_anniv"] = w("2026-09-04", "2026-10-04"); df["f_post"] = w("2026-10-05", "2026-10-07"); df["siren"] = w("2026-08-20", "2026-09-03")
df["ly"] = np.log1p(df["rev"]); df["lp"] = np.log1p(df["payers"])
res = {"n_obs": int(len(df)), "n_servers": int(df["s"].nunique()), "open_range": [str(min(op.values()))[:10], str(max(op.values()))[:10]]}
for y in ("ly", "lp"):
    for spec, extra in (("基础", ""), ("+海妖上新期", " + siren")):
        f = f"{y} ~ C(s) + C(age_wk) + C(dow) + f_summer + f_wc + f_circus + f_anniv + f_post{extra}"
        mm = smf.ols(f, data=df).fit(cov_type="cluster", cov_kwds={"groups": df["s"]})
        d = {}
        for k in ("f_summer", "f_wc", "f_circus", "f_anniv", "f_post"):
            b, se, p = mm.params[k], mm.bse[k], mm.pvalues[k]
            d[k] = {"eff": round(math.exp(b) - 1, 4), "ci": [round(math.exp(b - 1.96 * se) - 1, 4), round(math.exp(b + 1.96 * se) - 1, 4)], "p": round(float(p), 4)}
        res[f"{y}|{spec}"] = d
        # 服龄曲线（每周相对首周）
        res[f"{y}|{spec}|age"] = {int(k.split("[T.")[1].rstrip("]")): round(math.exp(v) - 1, 3) for k, v in mm.params.items() if k.startswith("C(age_wk)")}
gt["panel"] = res
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("服", res["n_servers"], "观测", res["n_obs"], "开服日范围", res["open_range"])
nm = {"f_summer": "夏日恋语", "f_wc": "世界杯+深海", "f_circus": "马戏", "f_anniv": "周年", "f_post": "周年节后3天"}
for key in [k for k in res if k.count("|") == 1]:
    print("==", "流水" if key.startswith("ly") else "付费人数", key.split("|")[1])
    for k, v in res[key].items(): print(f"  {nm[k]}: {v['eff']*100:+.1f}% [95%CI {v['ci'][0]*100:+.1f}%, {v['ci'][1]*100:+.1f}%] p={v['p']}")
a = res["ly|+海妖上新期|age"]; print("服龄曲线(流水,相对开服首周)", {k: a[k] for k in sorted(a) if k % 4 == 0})
