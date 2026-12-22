"""含金量公式变体对比（12-10）：现行 = 付费日序权重按窗口 N 归一 × 登录门控²；
B1 = 去门控；B2 = 去门控 + 权重固定按 7 天刻度（第 k 个付费日权重与窗口长短无关，封顶 7.5）。只看对排名 / 结论的影响。"""
import json, os, collections
HERE = os.path.dirname(os.path.abspath(__file__))
E = json.load(open(os.path.join(HERE, "effect.json"), encoding="utf-8"))["units"]
raw = json.load(open(os.path.join(HERE, "raw.json"), encoding="utf-8")); rawl = json.load(open(os.path.join(HERE, "raw_line.json"), encoding="utf-8"))
def w(x, N): return 1.0 if N == 1 else 1 + 6.5 * (x - 1) / (N - 1)
def w7(k): return min(7.5, 1 + 6.5 * (k - 1) / 6)
U = {}
for fn in raw:
    lg = {r["uid"]: set(int(x) for x in str(r["ds"]).split(",") if x) for r in raw[fn]["logins"]}
    line = collections.defaultdict(lambda: collections.defaultdict(dict))
    for r in rawl[fn]:
        for x in r["s"].split(","):
            d, a = x.split(":"); line[r["ln"]][r["uid"]][int(d)] = line[r["ln"]][r["uid"]].get(int(d), 0) + float(a)
    U[fn] = (lg, line)
out = []
for x in E:
    lg, line = U[x["f"]]; lines = list(line) if x["kind"] == "周" else [x["name"].split("·第")[0]]
    o, N = x["o"], x["N"]; per = collections.defaultdict(collections.Counter)
    for ln in lines:
        for uid, dd in line[ln].items():
            for d, a in dd.items():
                if o <= d < o + N and a > 0: per[uid][d - o + 1] += a
    R = s0 = s1 = s2 = 0
    for uid, pays in per.items():
        xs = sorted(pays); L = max(len([d for d in lg.get(uid, ()) if o <= d < o + N]), len(xs)); g = (min(L, N) / N) ** 2
        b = sum(w(k, N) * pays[x_] for k, x_ in enumerate(xs, 1)); c = sum(w7(k) * pays[x_] for k, x_ in enumerate(xs, 1))
        R += sum(pays.values()); s0 += b * g; s1 += b; s2 += c
    out.append(dict(f=x["f"], name=x["name"], kind=x["kind"], N=N, days=x["days"], arpc_d=x["arpc_d"], Q0=s0 / R / 7.5, Q1=s1 / R / 7.5, Q2=s2 / R / 7.5))
for kind in ("周", "模块"):
    xs = [x for x in out if x["kind"] == kind]
    for q in ("Q0", "Q1", "Q2"):
        base = sum(x[q] * x["arpc_d"] for x in xs) / sum(x["arpc_d"] for x in xs)
        for x in xs: x["E" + q[1]] = x["arpc_d"] * x[q] / base
    for k in ("E0", "E1", "E2"):
        for i, x in enumerate(sorted(xs, key=lambda x: -x[k]), 1): x["r" + k[1]] = i
    print(f"== {kind}")
    print("  名称 | 天 | 付费天 | 含金量 现行 / 去门控 / 去门控+固定7天刻度 | 效果分排名 现行 / B1 / B2")
    for x in sorted(xs, key=lambda x: x["r0"]):
        print(f"  {x['f']} {x['name']} | {x['N']} | {x['days']:.2f} | {x['Q0']:.3f} / {x['Q1']:.3f} / {x['Q2']:.3f} | {x['r0']} / {x['r1']} / {x['r2']}")
json.dump(out, open(os.path.join(HERE, "q_variants.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
