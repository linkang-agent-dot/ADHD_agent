"""复刻超哥 r5a 验证三步（X3 + P2 同口径）：含金量 B 版、去登录门控、周窗 N=7。
① 玩家层排序盲测：本周得分 S_B vs 基线「本周节日付费额」，预测下周节日付费额（Spearman ρ、Top5% 捕获），数胜场
② 内容层先行性：本周含金量变化方向 → 下周节日 ARPC 涨跌，命中率 vs 基线（ARPC 惯性 / ARPPU 变化 / 付费率变化）
③ 内容层质量：模块（周 × 形式，≥50 买家）含金量 vs 买家下周节日续付的「超额续付率」（按本周全游戏付费额分 4 档扣掉期望），对比 ARPPU、买家数
节日周：P2 = 节日包收入 ≥ $100k 的周；X3 = 三节各自节日周。→ validate.json + validate_output.txt"""
import json, os, collections, math
HERE = os.path.dirname(os.path.abspath(__file__))
def w(k, N=7): return 1 + 6.5 * (k - 1) / (N - 1)
def S(pays):  # pays {day: amt}
    return sum(w(k) * pays[d] for k, d in enumerate(sorted(pays), 1))
def rank(v):
    o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
    while i < len(o):
        j = i
        while j < len(o) and v[o[j]] == v[o[i]]: j += 1
        for k in range(i, j): r[o[k]] = (i + j - 1) / 2
        i = j
    return r
def spear(a, b):
    ra, rb = rank(a), rank(b); n = len(a); ma, mb = sum(ra) / n, sum(rb) / n
    c = sum((x - ma) * (y - mb) for x, y in zip(ra, rb)); d = (sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb)) ** .5
    return c / d if d else 0
def cap(score, y, p=.05):
    idx = sorted(range(len(y)), key=lambda i: (-score[i], i)); k = max(1, int(len(y) * p)); return sum(y[i] for i in idx[:k]) / sum(y)
def tier(x): return 0 if x < 20 else 1 if x < 100 else 2 if x < 500 else 3
# —— 统一结构：weeks = [(label, {uid: [(day, form, amt)]})]，按时间连续；form '_' = 非节日 ——
def load_p2():
    raw = json.load(open(os.path.join(HERE, "p2_raw.json"), encoding="utf-8")); seq = []
    for wk in sorted(raw):
        U = {}
        for uid, s in raw[wk].items():
            U[uid] = [(int(a), b, float(c)) for a, b, c in (x.split("|") for x in s.split(","))]
        seq.append((wk, U))
    fest = [sum(a for v in U.values() for _, f, a in v if f != "_") >= 100000 for _, U in seq]
    return seq, fest
def load_x3():
    raw = json.load(open(os.path.join(HERE, "raw.json"), encoding="utf-8")); rl = json.load(open(os.path.join(HERE, "raw_line.json"), encoding="utf-8"))
    out = []
    for fn, nw in (("周年", 4), ("万圣", 3), ("黑五", 3)):
        tot = collections.defaultdict(dict)
        for r in raw[fn]["orders"]: tot[r["uid"]][int(r["d"])] = (float(r["a"]), float(r["f"]))
        ln = collections.defaultdict(list)
        for r in rl[fn]:
            for x in r["s"].split(","):
                d, a = x.split(":"); ln[r["uid"]].append((int(d), r["ln"], float(a)))
        seq = []
        for i in range(nw):
            U = {}
            for uid, dd in tot.items():
                v = [(d - 7 * i + 1, "_", a - f) for d, (a, f) in dd.items() if 7 * i <= d < 7 * i + 7 and a - f > 0.001]
                v += [(d - 7 * i + 1, f, a) for d, f, a in ln.get(uid, []) if 7 * i <= d < 7 * i + 7 and a > 0]
                if v: U[uid] = v
            seq.append((f"{fn}W{i+1}", U))
        out.append((seq, [True] * nw))
    return out
def fest_pays(v, form=None):
    p = collections.Counter()
    for d, f, a in v:
        if f != "_" and (form is None or f == form): p[d] += a
    return p
def week_stats(U):
    payers = len(U); R = Ssum = 0; buyers = 0
    for v in U.values():
        p = fest_pays(v)
        if p: buyers += 1; R += sum(p.values()); Ssum += S(p)
    return dict(payers=payers, buyers=buyers, rev=R, Q=Ssum / (R * 7.5) if R else None, arpc=R / payers, arppu=R / buyers if buyers else None, payrate=buyers / payers)
def run(seqs, name):
    s1, s2, s3 = [], [], []
    for seq, fest in seqs:
        st = [week_stats(U) for _, U in seq]
        for t in range(len(seq) - 1):
            if not (fest[t] and fest[t + 1]): continue
            U0, U1 = seq[t][1], seq[t + 1][1]
            # ① 玩家层
            vo, sb, y = [], [], []
            for uid, v in U0.items():
                p = fest_pays(v); vo.append(sum(p.values())); sb.append(S(p)); y.append(sum(fest_pays(U1.get(uid, [])).values()))
            if sum(y) > 0:
                s1.append(dict(pair=f"{seq[t][0]}→{seq[t+1][0]}", n=len(y), rho_vo=spear(vo, y), rho_sb=spear(sb, y), cap_vo=cap(vo, y), cap_sb=cap(sb, y)))
            # ② 先行性（需要 t-1 也是节日周）
            if t >= 1 and fest[t - 1]:
                a, b, c = st[t - 1], st[t], st[t + 1]
                s2.append(dict(pair=seq[t][0], dQ=b["Q"] - a["Q"], dARPC_now=b["arpc"] / a["arpc"] - 1, dARPPU=b["arppu"] / a["arppu"] - 1,
                               dPay=b["payrate"] - a["payrate"], dARPC_next=c["arpc"] / b["arpc"] - 1))
            # ③ 模块质量：基线续付率按本周全游戏付费档
            base = collections.defaultdict(lambda: [0, 0]); info = {}
            for uid, v in U0.items():
                if not fest_pays(v): continue
                tr = tier(sum(a for _, _, a in v)); cont = bool(fest_pays(U1.get(uid, [])))
                base[tr][0] += 1; base[tr][1] += cont; info[uid] = (tr, cont)
            forms = collections.defaultdict(list)
            for uid, v in U0.items():
                for f in {f for _, f, _ in v if f != "_"}: forms[f].append(uid)
            for f, us in forms.items():
                if len(us) < 50: continue
                R = Ssum = 0
                for uid in us:
                    p = fest_pays(U0[uid], f); R += sum(p.values()); Ssum += S(p)
                act = sum(info[u][1] for u in us) / len(us); exp = sum(base[info[u][0]][1] / base[info[u][0]][0] for u in us) / len(us)
                s3.append(dict(week=seq[t][0], form=f, n=len(us), Q=Ssum / (R * 7.5), arppu=R / len(us), excess=act - exp, cont=act))
    L = [f"\n######## {name} ########"]
    w1 = sum(1 for x in s1 if x["rho_sb"] > x["rho_vo"])
    L.append(f"① 玩家层排序盲测：{len(s1)} 组周对，S_B 的 ρ 胜基线 {w1}/{len(s1)}；平均 ρ 基线 {sum(x['rho_vo'] for x in s1)/len(s1):.3f} → S_B {sum(x['rho_sb'] for x in s1)/len(s1):.3f}；"
             f"Top5% 捕获 {sum(x['cap_vo'] for x in s1)/len(s1)*100:.1f}% → {sum(x['cap_sb'] for x in s1)/len(s1)*100:.1f}%")
    if s2:
        hit = lambda k: sum(1 for x in s2 if (x[k] > 0) == (x["dARPC_next"] > 0)) / len(s2)
        hitneg = lambda k: sum(1 for x in s2 if (x[k] > 0) != (x["dARPC_next"] > 0)) / len(s2)
        L.append(f"② 先行性：{len(s2)} 个周点，下周 ARPC 涨跌方向命中率 —— 含金量变化 {hit('dQ')*100:.0f}% · ARPC 惯性 {hit('dARPC_now')*100:.0f}%（反向 {hitneg('dARPC_now')*100:.0f}%）· ARPPU 变化 {hit('dARPPU')*100:.0f}% · 付费率变化 {hit('dPay')*100:.0f}%；"
                 f"ρ(含金量变化, 下周ARPC变化) = {spear([x['dQ'] for x in s2], [x['dARPC_next'] for x in s2]):.2f}，ρ(ARPC惯性) = {spear([x['dARPC_now'] for x in s2], [x['dARPC_next'] for x in s2]):.2f}")
    if s3:
        ex = [x["excess"] for x in s3]
        L.append(f"③ 模块质量：{len(s3)} 个模块周，ρ(含金量, 超额续付率) = {spear([x['Q'] for x in s3], ex):.2f}；对照 ρ(ARPPU, 超额续付) = {spear([x['arppu'] for x in s3], ex):.2f}，ρ(买家数, 超额续付) = {spear([x['n'] for x in s3], ex):.2f}")
        q = sorted(s3, key=lambda x: x["Q"]); k = len(q) // 3
        L.append(f"   含金量三分位：低 Q {sum(x['Q'] for x in q[:k])/k:.2f} → 超额续付 {sum(x['excess'] for x in q[:k])/k*100:+.1f}pt · 中 → {sum(x['excess'] for x in q[k:2*k])/k*100:+.1f}pt · 高 Q {sum(x['Q'] for x in q[2*k:])/len(q[2*k:]):.2f} → {sum(x['excess'] for x in q[2*k:])/len(q[2*k:])*100:+.1f}pt")
    return dict(s1=s1, s2=s2, s3=s3), L
res = {}; out = []
r, L = run(load_x3(), "X3（周年 / 万圣 / 黑五）"); res["X3"] = r; out += L
seq, fest = load_p2(); r, L = run([(seq, fest)], f"P2（2026-01-05 起 {len(seq)} 周，节日周 {sum(fest)} 个）"); res["P2"] = r; out += L
json.dump(res, open(os.path.join(HERE, "validate.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(os.path.join(HERE, "validate_output.txt"), "w", encoding="utf-8").write("\n".join(out)); print("\n".join(out))
