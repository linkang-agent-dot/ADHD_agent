"""X3 节日 ARPC 低于 P2：是玩家付费能力本身弱，还是钱没花在节日上？（12-10）
节日 ARPC = 全游戏 ARPC × 节日占比（节日收入 ÷ 全游戏收入）。按玩家当周全游戏付费额分档，做 shift-share：
  能力效应 = 用 P2 的分档人数结构 × X3 各档的节日人均 → 看 X3 节日 ARPC 能涨多少（如果 X3 的人和 P2 一样有钱）
  投放效应 = 用 X3 的分档人数结构 × P2 各档的节日人均 → 看 X3 节日 ARPC 能涨多少（如果 X3 的人像 P2 一样把钱花在节日上）
周对齐同 week_structure.py（P2 节日段 35 周 / X3 三节 10 周）。→ capacity.json / capacity_output.txt"""
import json, os, collections, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__))
TIERS = [("<$20", 0, 20), ("$20-100", 20, 100), ("$100-500", 100, 500), ("$500-2000", 500, 2000), ("$2000+", 2000, 1e12)]
def tier(x): return next(n for n, a, b in TIERS if a <= x < b)
def week_users():
    out = {"P2": [], "X3": []}
    raw = json.load(open(os.path.join(HERE, "p2_raw.json"), encoding="utf-8")); ud = collections.defaultdict(list); drev = collections.Counter()
    for wk, U in raw.items():
        m = dt.date.fromisoformat(wk)
        for uid, s in U.items():
            for x in s.split(","):
                d, f, a = x.split("|"); day = m + dt.timedelta(days=int(d) - 1); ud[uid].append((day, f != "_", float(a)))
                if f != "_": drev[day] += float(a)
    hot = sorted(d for d in drev if drev[d] >= 8000); segs, cur = [], []
    for d in hot:
        if cur and (d - cur[-1]).days > 3: segs.append((cur[0], cur[-1])); cur = []
        cur.append(d)
    if cur: segs.append((cur[0], cur[-1]))
    for a, b in segs:
        n = (b - a).days + 1
        for i in range(n // 7 + (1 if n % 7 >= 5 else 0)):
            s0 = a + dt.timedelta(days=7 * i); s1 = s0 + dt.timedelta(days=7); W = {}
            for uid, v in ud.items():
                t = sum(x for d, _, x in v if s0 <= d < s1); f = sum(x for d, fe, x in v if fe and s0 <= d < s1)
                if t > 0: W[uid] = (t, f)
            out["P2"].append((f"P2 {a:%m-%d} W{i+1}", W))
    xr = json.load(open(os.path.join(HERE, "raw.json"), encoding="utf-8"))
    for fn, nw in (("周年", 4), ("万圣", 3), ("黑五", 3)):
        for i in range(nw):
            W = collections.defaultdict(lambda: [0.0, 0.0])
            for r in xr[fn]["orders"]:
                if 7 * i <= int(r["d"]) < 7 * i + 7: W[r["uid"]][0] += float(r["a"]); W[r["uid"]][1] += float(r["f"])
            out["X3"].append((f"X3 {fn} W{i+1}", {u: tuple(v) for u, v in W.items() if v[0] > 0}))
    return out
WU = week_users(); res = {}
for proj, wks in WU.items():
    n = len(wks); agg = {"payers": 0, "tot": 0, "fest": 0}; tp = collections.Counter(); tt = collections.Counter(); tf = collections.Counter()
    top = []
    for _, W in wks:
        agg["payers"] += len(W); agg["tot"] += sum(t for t, f in W.values()); agg["fest"] += sum(f for t, f in W.values())
        for t, f in W.values(): k = tier(t); tp[k] += 1; tt[k] += t; tf[k] += f
        s = sorted((t for t, f in W.values()), reverse=True); k1 = max(1, len(s) // 100); top.append(sum(s[:k1]) / k1)
    res[proj] = dict(weeks=n, payers_wk=agg["payers"] / n, arpc_all=agg["tot"] / agg["payers"], arpc_fest=agg["fest"] / agg["payers"], fest_share=agg["fest"] / agg["tot"],
                     top1_avg=sum(top) / n,
                     tiers={k: dict(pct=tp[k] / agg["payers"], spend=tt[k] / tp[k] if tp[k] else 0, fest_pp=tf[k] / tp[k] if tp[k] else 0,
                                    fest_share=tf[k] / tt[k] if tt[k] else 0, rev_share=tt[k] / agg["tot"]) for k, _, _ in TIERS})
P2, X3 = res["P2"], res["X3"]; K = [k for k, _, _ in TIERS]
cf = lambda mix, pp: sum(mix["tiers"][k]["pct"] * pp["tiers"][k]["fest_pp"] for k in K)
res["shift_share"] = dict(x3_actual=X3["arpc_fest"], p2_actual=P2["arpc_fest"],
                          x3_if_p2_capacity=cf(P2, X3),   # X3 投放方式 + P2 人群贫富结构
                          x3_if_p2_allocation=cf(X3, P2))  # X3 人群贫富结构 + P2 投放方式
L = []
for proj in ("P2", "X3"):
    r = res[proj]
    L.append(f"== {proj}（{r['weeks']} 个节日周，周均付费人数 {r['payers_wk']:.0f}）全游戏 ARPC ${r['arpc_all']:.1f} · 节日 ARPC ${r['arpc_fest']:.1f} · 节日占比 {r['fest_share']*100:.1f}% · 每周 Top1% 玩家人均 ${r['top1_avg']:.0f}")
    for k in K:
        t = r["tiers"][k]
        L.append(f"   {k:<10} 人数占比 {t['pct']*100:5.1f}% · 周人均全游戏 ${t['spend']:7.1f} · 收入占比 {t['rev_share']*100:5.1f}% · 节日人均 ${t['fest_pp']:6.1f} · 本档节日占比 {t['fest_share']*100:5.1f}%")
s = res["shift_share"]
L.append(f"\n拆解：节日 ARPC  X3 ${s['x3_actual']:.1f} vs P2 ${s['p2_actual']:.1f}（差 ${s['p2_actual']-s['x3_actual']:.1f}）")
L.append(f"  全游戏 ARPC 比 {X3['arpc_all']/P2['arpc_all']:.2f} × 节日占比比 {X3['fest_share']/P2['fest_share']:.2f} = {X3['arpc_fest']/P2['arpc_fest']:.2f}")
L.append(f"  如果 X3 玩家贫富结构和 P2 一样（各档节日人均保持 X3 的）：${s['x3_if_p2_capacity']:.1f}（+${s['x3_if_p2_capacity']-s['x3_actual']:.1f}）")
L.append(f"  如果 X3 各档像 P2 一样往节日花钱（人群结构保持 X3 的）：${s['x3_if_p2_allocation']:.1f}（+${s['x3_if_p2_allocation']-s['x3_actual']:.1f}）")
json.dump(res, open(os.path.join(HERE, "capacity.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(os.path.join(HERE, "capacity_output.txt"), "w", encoding="utf-8").write("\n".join(L)); print("\n".join(L))
