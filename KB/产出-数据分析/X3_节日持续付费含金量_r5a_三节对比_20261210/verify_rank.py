"""按超哥 r5a 第⑤步的实证法：本周得分 → 预测下周节日付费额（排序），对比基线「本周节日付费额」（≈超哥的 VO / ROI7）。
人群 = 本周全游戏付费玩家（≈DNU 口径，本周节日 $0 的人得 0 分，即超哥说的盲区）。指标：Spearman ρ、Top 5% / Top 20% 捕获下周节日收入占比。"""
import json, os, collections
HERE = os.path.dirname(os.path.abspath(__file__)); raw = json.load(open(os.path.join(HERE, "raw.json"), encoding="utf-8"))
def w(x, N): return 1 + 6.5 * (x - 1) / (N - 1)
def rank(v):
    o = sorted(range(len(v)), key=lambda i: v[i]); r = [0] * len(v); i = 0
    while i < len(o):
        j = i
        while j < len(o) and v[o[j]] == v[o[i]]: j += 1
        for k in range(i, j): r[o[k]] = (i + j - 1) / 2
        i = j
    return r
def spear(a, b):
    ra, rb = rank(a), rank(b); n = len(a); ma, mb = sum(ra) / n, sum(rb) / n
    c = sum((x - ma) * (y - mb) for x, y in zip(ra, rb)); return c / (sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb)) ** .5
def cap(score, y, p):
    idx = sorted(range(len(y)), key=lambda i: (-score[i], i)); k = max(1, int(len(y) * p)); return sum(y[i] for i in idx[:k]) / sum(y)
res = collections.defaultdict(list); NW = {"周年": 4, "万圣": 3, "黑五": 3}
for fn, F in raw.items():
    rb = {r["uid"]: r["rb"] for r in F["rl"]}
    lg = {r["uid"]: set(int(x) for x in str(r["ds"]).split(",") if x) for r in F["logins"]}
    od = collections.defaultdict(dict)
    for r in F["orders"]: od[r["uid"]][int(r["d"])] = (float(r["a"]), float(r["f"]))
    for t in range(NW[fn] - 1):
        o = 7 * t; feats = collections.defaultdict(list)
        for uid, dd in od.items():
            if not any(o <= d < o + 7 and v[0] > 0 for d, v in dd.items()): continue
            pays = {d - o + 1: v[1] for d, v in dd.items() if o <= d < o + 7 and v[1] > 0}
            L = max(len([d for d in lg.get(uid, ()) if o <= d < o + 7]), len(pays)); g = (L / 7) ** 2; xs = sorted(pays)
            nxt = sum(v[1] for d, v in dd.items() if o + 7 <= d < o + 14)
            for b in ("全部", rb.get(uid, "非R")):
                f = feats[b]
                f.append(dict(vo=sum(pays.values()), days=len(xs), SA=sum(w(x, 7) * pays[x] for x in xs) * g,
                              SB=sum(w(k, 7) * pays[x] for k, x in enumerate(xs, 1)) * g, all=sum(v[0] for d, v in dd.items() if o <= d < o + 7), y=nxt))
        for b, f in feats.items():
            y = [r["y"] for r in f]
            if sum(y) == 0 or len(f) < 30: continue
            res[b].append({k: (spear([r[k] for r in f], y), cap([r[k] for r in f], y, .05), cap([r[k] for r in f], y, .2)) for k in ("vo", "all", "days", "SA", "SB")} | {"n": len(f), "pair": f"{fn} W{t+1}→W{t+2}"})
out = {}
NM = {"vo": "本周节日付费额(基线)", "all": "本周全游戏付费额", "days": "本周节日付费天数", "SA": "S_A", "SB": "S_B"}
for b in ("全部", "超R", "大R", "中R", "小R"):
    rows = res[b]; print(f"== {b}（{len(rows)} 组周对，平均 n={sum(r['n'] for r in rows)/len(rows):.0f}）")
    for k in NM:
        m = [sum(r[k][i] for r in rows) / len(rows) for i in range(3)]; wins = sum(1 for r in rows if r[k][0] > r["vo"][0])
        out.setdefault(b, {})[NM[k]] = {"rho": m[0], "top5": m[1], "top20": m[2], "rho胜基线组数": wins, "组数": len(rows)}
        print(f"   {NM[k]:<14} ρ {m[0]:.3f}  Top5%捕获 {m[1]*100:.1f}%  Top20%捕获 {m[2]*100:.1f}%  ρ胜基线 {wins}/{len(rows)}")
json.dump({"summary": out, "pairs": res}, open(os.path.join(HERE, "verify_rank.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
