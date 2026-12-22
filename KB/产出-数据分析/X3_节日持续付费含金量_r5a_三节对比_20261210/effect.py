"""内容效果分（评估用，不做预测）：
  效果分 E = 日均 ARPC 贡献 × 持续性系数
          = [付费率 × ARPPU ÷ 窗口天数] × [含金量 ÷ 基准含金量]
  - 日均 ARPC 贡献：这块内容在它自己的窗口里，平均每个付费玩家每天带来多少钱（$）。窗口天数归一，长短窗口可比
  - 持续性系数：这笔钱比「三节平均水平」更持续（>1）还是更一次性（<1）。基准 = 三节全部内容按收入加权的含金量 B
  - 原因 = 三个因子相对基准的倍数（付费率 / 日均 ARPPU / 持续性）+ 各 R 档贡献
读 raw.json、raw_line.json → effect.json + 效果分.md"""
import json, os, collections, math
HERE = os.path.dirname(os.path.abspath(__file__))
raw = json.load(open(os.path.join(HERE, "raw.json"), encoding="utf-8")); rawl = json.load(open(os.path.join(HERE, "raw_line.json"), encoding="utf-8"))
FE = ["周年", "万圣", "黑五"]; NW = {"周年": 4, "万圣": 3, "黑五": 3}; RB = ["超R", "大R", "中R", "小R", "非R"]
def w(x, N): return 1.0 if N == 1 else 1 + 6.5 * (x - 1) / (N - 1)
U = {}
for fn in FE:
    F = raw[fn]; rb = {r["uid"]: r["rb"] for r in F["rl"]}
    lg = {r["uid"]: set(int(x) for x in str(r["ds"]).split(",") if x) for r in F["logins"]}
    payd = collections.defaultdict(set)
    for r in F["orders"]:
        if float(r["a"]) > 0: payd[r["uid"]].add(int(r["d"]))
    line = collections.defaultdict(lambda: collections.defaultdict(dict))
    for r in rawl[fn]:
        for x in r["s"].split(","):
            d, a = x.split(":"); line[r["ln"]][r["uid"]][int(d)] = line[r["ln"]][r["uid"]].get(int(d), 0) + float(a)
    U[fn] = dict(rb=rb, lg=lg, payd=payd, line=line)
def unit(fn, lines, o, N, name):
    X = U[fn]; den = {u for u, ds in X["payd"].items() if any(o <= d < o + N for d in ds)}
    per = collections.defaultdict(collections.Counter)
    for ln in lines:
        for uid, dd in X["line"][ln].items():
            for d, a in dd.items():
                if o <= d < o + N and a > 0: per[uid][d - o + 1] += a
    R = S = 0; byr = collections.Counter(); days = 0
    for uid, pays in per.items():
        xs = sorted(pays); L = max(len([d for d in X["lg"].get(uid, ()) if o <= d < o + N]), len(xs))
        s = sum(w(k, N) * pays[x] for k, x in enumerate(xs, 1)) * (min(L, N) / N) ** 2
        R += sum(pays.values()); S += s; byr[X["rb"].get(uid, "非R")] += sum(pays.values()); days += len(xs)
    u = len(per)
    return dict(f=fn, name=name, o=o, N=N, u=u, den=len(den), rev=R, payrate=u / len(den), arppu_d=R / u / N, Q=S / (R * 7.5),
                days=days / u, arpc_d=R / len(den) / N, byr={b: byr[b] / R for b in RB})
units = []
for fn in FE:
    for i in range(NW[fn]): units.append(unit(fn, list(U[fn]["line"]), 7 * i, 7, f"W{i+1}") | {"kind": "周"})
    for ln, us in U[fn]["line"].items():
        ds = sorted({d for dd in us.values() for d, a in dd.items() if a > 0})
        cnt = collections.Counter(d for dd in us.values() for d, a in dd.items() if a > 0)
        act = [d for d in ds if cnt[d] >= 5]                  # 有效日 = 至少 5 人付费（去掉零星尾单）
        runs, cur = [], []
        for d in act:                                        # 连续空档 ≥2 天就切成新一轮（复开 / 分期）
            if cur and d - cur[-1] > 2: runs.append(cur); cur = []
            cur.append(d)
        if cur: runs.append(cur)
        runs = [r for r in runs if len(r) >= 2]
        for j, r in enumerate(runs):
            nm = ln + (f"·第{j+1}轮" if len(runs) > 1 else "")
            units.append(unit(fn, [ln], r[0], r[-1] - r[0] + 1, nm) | {"kind": "模块"})
# 基准：三节全部模块按收入加权的含金量；付费率 / 日均 ARPPU 基准用同类单位的中位数（只用于解释倍数）
Q0s = {k: sum(x["Q"] * x["rev"] for x in units if x["kind"] == k) / sum(x["rev"] for x in units if x["kind"] == k) for k in ("周", "模块")}
med = lambda k, xs: sorted(x[k] for x in xs)[len(xs) // 2]
for kind in ("周", "模块"):
    xs = [x for x in units if x["kind"] == kind]; Q0 = Q0s[kind]; P0, A0, C0 = med("payrate", xs), med("arppu_d", xs), med("arpc_d", xs)
    for x in xs:
        x["E"] = x["arpc_d"] * x["Q"] / Q0
        x["f_pay"], x["f_dep"], x["f_con"] = x["payrate"] / P0, x["arppu_d"] / A0, x["Q"] / Q0
        x["E_idx"] = x["E"] / (C0)                       # 相对「中位单位、含金量=基准」的倍数
        fs = {"广度(付费率)": x["f_pay"], "深度(日均ARPPU)": x["f_dep"], "持续性": x["f_con"]}
        k = max(fs, key=lambda k: abs(math.log(fs[k]))); x["why"] = k + ("高" if fs[k] > 1 else "低")
        x["top_r"] = max(x["byr"], key=x["byr"].get)
json.dump({"Q0": Q0s, "units": units}, open(os.path.join(HERE, "effect.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
L = [f"# 内容效果分 E = 日均 ARPC 贡献 × (含金量 ÷ 同类基准含金量)；基准：周 {Q0s['周']:.3f} / 模块 {Q0s['模块']:.3f}\n", "因子倍数 = 相对同类单位中位数（>1 拉高，<1 拉低）；主因 = 偏离 1 最远的因子（标高/低）。\n"]
for kind in ("周", "模块"):
    xs = sorted([x for x in units if x["kind"] == kind], key=lambda x: -x["E"])
    L.append(f"\n## {kind}排名\n\n| # | 节日·{kind} | 天 | **效果分 $/人/天** | 日均ARPC | 付费率 ×倍 | 日均ARPPU ×倍 | 含金量 ×倍 | 付费天 | 主因 | 收入最大R档 |\n|---|---|---|---|---|---|---|---|---|---|---|")
    for i, x in enumerate(xs, 1):
        L.append(f"| {i} | {x['f']} {x['name']} | {x['N']} | **{x['E']:.2f}** | {x['arpc_d']:.2f} | {x['payrate']*100:.1f}% ×{x['f_pay']:.2f} | ${x['arppu_d']:.1f} ×{x['f_dep']:.2f} | {x['Q']:.3f} ×{x['f_con']:.2f} | {x['days']:.2f} | {x['why']} | {x['top_r']} {x['byr'][x['top_r']]*100:.0f}% |")
open(os.path.join(HERE, "效果分.md"), "w", encoding="utf-8").write("\n".join(L) + "\n"); print("\n".join(L))
