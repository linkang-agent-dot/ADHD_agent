"""r5a 含金量 · 计算。读 raw.json → gt.json。公式见 KB/方法论/汇报与分享模板_力总验收页_超哥方案分享_20261210.md 第三节：
S = Σ w(x)·R × (L/N)²，w(x)=1+6.5(x-1)/(N-1)；A 版 x=窗口第几天，B 版 x=第几个付费日；Q = ΣS/(ΣR×7.5)。
单周模型：节日开场起每 7 天一周（各节都取前 3 周，周年另有 W4），钱 = 节日包。单活动模型：大富翁 4 期，钱 = 大富翁线包。"""
import json, os, collections
HERE = os.path.dirname(os.path.abspath(__file__))
raw = json.load(open(os.path.join(HERE, "raw.json"), encoding="utf-8"))
RB = ["超R", "大R", "中R", "小R", "非R"]
def w(x, N): return 1.0 if N == 1 else 1 + 6.5 * (x - 1) / (N - 1)
def score(pays, N, L):  # pays: {x:amount}, x 从 1 起
    xs = sorted(pays); tot = sum(pays.values()); L = max(L, len(xs)); gate = (min(L, N) / N) ** 2
    sa = sum(w(x, N) * pays[x] for x in xs) * gate
    sb = sum(w(k, N) * pays[x] for k, x in enumerate(xs, 1)) * gate
    return tot, sa, sb, len(xs), L
def auc(pos, neg):
    if not pos or not neg: return None
    allv = sorted([(v, 1) for v in pos] + [(v, 0) for v in neg]); r = {}; i = 0
    while i < len(allv):
        j = i
        while j < len(allv) and allv[j][0] == allv[i][0]: j += 1
        for k in range(i, j): r.setdefault(allv[k][0], (i + j + 1) / 2)
        i = j
    rs = sum(r[v] for v in pos); n1, n0 = len(pos), len(neg)
    return (rs - n1 * (n1 + 1) / 2) / (n1 * n0)
recs = []      # 每行 = 玩家 × 窗口
denom = collections.Counter()   # (节, 模型, 窗口, rb) → 同窗全游戏付费人数
for fn, F in raw.items():
    rb = {r["uid"]: r["rb"] for r in F["rl"]}
    login = {r["uid"]: set(int(x) for x in str(r["ds"]).split(",") if x != "") for r in F["logins"]}
    od = collections.defaultdict(dict)
    for r in F["orders"]: od[r["uid"]][int(r["d"])] = (float(r["a"]), float(r["f"]), float(r["mo"]))
    st = F["meta"]["start"][:10]
    import datetime as dt
    d0 = dt.date.fromisoformat(st)
    wins = [("周", f"W{i+1}", 7 * i, 7, 1) for i in range(F["meta"]["days"] // 7)]
    wins += [("大富翁", ph, (dt.date.fromisoformat(s) - d0).days, n, 2) for ph, s, n in F["meta"]["mono_ph"]]
    for model, wn, o, N, col in wins:
        for uid, days in od.items():
            inwin = {d - o + 1: v for d, v in days.items() if o <= d < o + N}
            if not any(v[0] > 0 for v in inwin.values()): continue
            denom[(fn, model, wn, rb.get(uid, "非R"))] += 1
            pays = {x: v[col] for x, v in inwin.items() if v[col] > 0}
            if not pays: continue
            L = len([d for d in login.get(uid, ()) if o <= d < o + N])
            tot, sa, sb, k, L = score(pays, N, L)
            recs.append(dict(f=fn, m=model, w=wn, uid=uid, rb=rb.get(uid, "非R"), R=tot, SA=sa, SB=sb, k=k, L=L, N=N))
# —— 汇总：节 × 模型 × R 档 ——
def agg(rows):
    R = sum(r["R"] for r in rows)
    return dict(u=len(rows), R=round(R), QA=sum(r["SA"] for r in rows) / (R * 7.5) if R else None, QB=sum(r["SB"] for r in rows) / (R * 7.5) if R else None,
                arppu=R / len(rows) if rows else None, k=sum(r["k"] for r in rows) / len(rows) if rows else None,
                one_day_rev=sum(r["R"] for r in rows if r["k"] == 1) / R if R else None)
gt = {"by_fest": {}, "by_win": [], "std": {}, "auc": {}, "kmix": {}}
FW = {"周": ["W1", "W2", "W3"], "大富翁": ["P1", "P2", "P3", "P4"]}  # 跨节主口径：周层前 3 周
for model, wl in FW.items():
    base = collections.Counter()
    for r in recs:
        if r["m"] == model and r["w"] in wl: base[r["rb"]] += r["R"]
    bs = {b: base[b] / sum(base.values()) for b in RB}
    gt["std"][model] = {"base_share": bs}
    for fn in raw:
        rows = [r for r in recs if r["f"] == fn and r["m"] == model and r["w"] in wl]
        dn = sum(v for (f, mm, ww, b), v in denom.items() if f == fn and mm == model and ww in wl)
        e = {"all": agg(rows) | {"payrate": len(rows) / dn}}
        for b in RB:
            rr = [r for r in rows if r["rb"] == b]; db = sum(v for (f, mm, ww, bb), v in denom.items() if f == fn and mm == model and ww in wl and bb == b)
            e[b] = agg(rr) | {"payrate": len(rr) / db if db else None, "denom": db}
        for v in ("QA", "QB"):
            e["all"][v + "_std"] = sum(bs[b] * (e[b][v] or 0) for b in RB)
        # 付费天数构成：k=1 / 2-3 / 4+ 的收入占比
        tot = sum(r["R"] for r in rows)
        e["kmix"] = {lab: sum(r["R"] for r in rows if lo <= r["k"] <= hi) / tot for lab, lo, hi in (("1天", 1, 1), ("2-3天", 2, 3), ("4天+", 4, 99))}
        gt["by_fest"].setdefault(model, {})[fn] = e
    for fn in raw:
        for wn in sorted({r["w"] for r in recs if r["f"] == fn and r["m"] == model}):
            rows = [r for r in recs if r["f"] == fn and r["m"] == model and r["w"] == wn]
            dn = sum(v for (f, mm, ww, b), v in denom.items() if f == fn and mm == model and ww == wn)
            gt["by_win"].append(dict(f=fn, m=model, w=wn, payrate=len(rows) / dn, denom=dn) | agg(rows))
# —— 答案卷：本窗得分能否预测下一窗还付（同模型、同 R 档内） ——
nxt = {"周": {"W1": "W2", "W2": "W3", "W3": "W4"}, "大富翁": {"P1": "P2", "P2": "P3", "P3": "P4"}}
paid = {(r["f"], r["m"], r["w"], r["uid"]) for r in recs}
for model in FW:
    res = {}
    for b in RB + ["全部"]:
        rows = [r for r in recs if r["m"] == model and r["w"] in nxt[model] and (b == "全部" or r["rb"] == b)
]
        rows = [r for r in rows if not (r["f"] != "周年" and model == "周" and r["w"] == "W3")]   # 万圣 / 黑五 没有完整 W4
        y = [(r, (r["f"], model, nxt[model][r["w"]], r["uid"]) in paid) for r in rows]
        e = {"n": len(y), "pos_rate": sum(1 for _, t in y if t) / len(y) if y else None}
        for feat, fx in (("总额", lambda r: r["R"]), ("付费天数", lambda r: r["k"]), ("S_A", lambda r: r["SA"]), ("S_B", lambda r: r["SB"]),
                         ("含金量A", lambda r: r["SA"] / r["R"]), ("含金量B", lambda r: r["SB"] / r["R"]), ("登录天", lambda r: r["L"] / r["N"])):
            e[feat] = auc([fx(r) for r, t in y if t], [fx(r) for r, t in y if not t])
        res[b] = e
    gt["auc"][model] = res
json.dump(gt, open(os.path.join(HERE, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
P = lambda v: "—" if v is None else f"{v*100:.1f}%"
for model in FW:
    print("=====", model, "（基准 R 收入占比", {b: f"{v*100:.0f}%" for b, v in gt["std"][model]["base_share"].items()}, ")")
    for fn, e in gt["by_fest"][model].items():
        a = e["all"]
        print(f" {fn}: 付费率 {P(a['payrate'])} 买家 {a['u']} 收入 ${a['R']:,} ARPPU ${a['arppu']:.0f} 平均付费天 {a['k']:.2f} | QA {a['QA']:.3f} QB {a['QB']:.3f} | 标化 QA {a['QA_std']:.3f} QB {a['QB_std']:.3f} | 收入构成 " + " ".join(f"{k}{P(v)}" for k, v in e["kmix"].items()))
        for b in RB:
            x = e[b]
            if x["u"]: print(f"    {b}: 付费率 {P(x['payrate'])} 买家 {x['u']} ARPPU ${x['arppu']:.0f} 天 {x['k']:.2f} QA {x['QA']:.3f} QB {x['QB']:.3f} 1天收入占比 {P(x['one_day_rev'])}")
    print(" -- 逐窗")
    for r in gt["by_win"]:
        if r["m"] == model: print(f"   {r['f']} {r['w']}: 付费率 {P(r['payrate'])} 买家 {r['u']} ARPPU ${r['arppu']:.0f} 天 {r['k']:.2f} QA {r['QA']:.3f} QB {r['QB']:.3f}")
    print(" -- 答案卷 AUC（预测下一窗还付；0.5=没用）")
    for b, e in gt["auc"][model].items():
        print(f"   {b}: n={e['n']} 续付率 {P(e['pos_rate'])} | " + " ".join(f"{k} {v:.3f}" for k, v in e.items() if k not in ("n", "pos_rate") and v is not None))
