"""逐周 / 逐期细拆 + 同比环比 + 大富翁对比。读 raw.json、raw_line.json → gt2.json + 细拆.md。
同比 = 不同节日同一周（期）位次；环比 = 同节日本周（期）vs 上一周（期）。含金量一律 B 版（第几个付费日加权），口径见 README。"""
import json, os, collections, datetime as dt, statistics as stt
HERE = os.path.dirname(os.path.abspath(__file__))
raw = json.load(open(os.path.join(HERE, "raw.json"), encoding="utf-8"))
rawl = json.load(open(os.path.join(HERE, "raw_line.json"), encoding="utf-8"))
RB = ["超R", "大R", "中R", "小R"]; FE = ["周年", "万圣", "黑五"]
NW = {"周年": 4, "万圣": 3, "黑五": 3}
def w(x, N): return 1.0 if N == 1 else 1 + 6.5 * (x - 1) / (N - 1)
def sb(pays, N, L):
    xs = sorted(pays); L = max(L, len(xs)); return sum(w(k, N) * pays[x] for k, x in enumerate(xs, 1)) * (min(L, N) / N) ** 2
# —— 底表 ——
U = {}
for fn in FE:
    F = raw[fn]; rb = {r["uid"]: r["rb"] for r in F["rl"]}
    lg = {r["uid"]: set(int(x) for x in str(r["ds"]).split(",") if x) for r in F["logins"]}
    allpay = collections.defaultdict(dict)
    for r in F["orders"]: allpay[r["uid"]][int(r["d"])] = float(r["a"])
    line = collections.defaultdict(lambda: collections.defaultdict(dict))   # uid → ln → d → amt
    for r in rawl[fn]:
        for x in r["s"].split(","):
            d, a = x.split(":"); line[r["uid"]][r["ln"]][int(d)] = line[r["uid"]][r["ln"]].get(int(d), 0) + float(a)
    U[fn] = dict(rb=rb, lg=lg, allpay=allpay, line=line, d0=dt.date.fromisoformat(F["meta"]["start"][:10]))
def window(fn, o, N, lines=None):
    """返回 [(uid, rb, R, S, k)]、分母 {rb: 全游戏付费人数}。lines=None 表示全部节日线"""
    X = U[fn]; den = collections.Counter(); out = []
    for uid, days in X["allpay"].items():
        if any(o <= d < o + N and a > 0 for d, a in days.items()): den[X["rb"].get(uid, "非R")] += 1; den["全部"] += 1
    for uid, lns in X["line"].items():
        pays = collections.Counter()
        for ln, dd in lns.items():
            if lines is None or ln in lines:
                for d, a in dd.items():
                    if o <= d < o + N and a > 0: pays[d - o + 1] += a
        if not pays: continue
        L = len([d for d in X["lg"].get(uid, ()) if o <= d < o + N])
        out.append((uid, X["rb"].get(uid, "非R"), sum(pays.values()), sb(pays, N, L), len(pays)))
    return out, den
def summ(rows, den, b="全部"):
    rr = [r for r in rows if b == "全部" or r[1] == b]; R = sum(r[2] for r in rr)
    return dict(u=len(rr), payrate=len(rr) / den[b] if den[b] else None, rev=R, arppu=R / len(rr) if rr else None,
                days=sum(r[4] for r in rr) / len(rr) if rr else None, Q=sum(r[3] for r in rr) / (R * 7.5) if R else None,
                one=sum(r[2] for r in rr if r[4] == 1) / R if R else None, ids={r[0] for r in rr})
gt = {"week": {}, "week_line": {}, "mono_phase": {}, "acts": [], "mono_cross": {}}
# —— 1. 逐周 × R ——
for fn in FE:
    for i in range(NW[fn]):
        rows, den = window(fn, 7 * i, 7)
        e = {b: summ(rows, den, b) for b in ["全部"] + RB}
        gt["week"][(fn, i + 1)] = e
    for i in range(NW[fn] - 1):     # 续付率：本周节日买家下周还买
        a, b2 = gt["week"][(fn, i + 1)], gt["week"][(fn, i + 2)]
        for b in ["全部"] + RB:
            a[b]["cont"] = len(a[b]["ids"] & b2["全部"]["ids"]) / a[b]["u"] if a[b]["u"] else None
# —— 2. 逐周 × 付费线 ——
for fn in FE:
    lines = sorted({ln for v in U[fn]["line"].values() for ln in v})
    for i in range(NW[fn]):
        _, den = window(fn, 7 * i, 7)
        tot = sum(r[2] for r in window(fn, 7 * i, 7)[0])
        for ln in lines:
            rows, _ = window(fn, 7 * i, 7, {ln})
            if rows: gt["week_line"][(fn, i + 1, ln)] = summ(rows, den) | {"rev_share": sum(r[2] for r in rows) / tot}
# —— 3. 大富翁逐期 ——
MP = {fn: raw[fn]["meta"]["mono_ph"] for fn in FE}
for fn in FE:
    for ph, s, n in MP[fn]:
        o = (dt.date.fromisoformat(s) - U[fn]["d0"]).days
        rows, den = window(fn, o, n, {"大富翁线"})
        gt["mono_phase"][(fn, ph)] = {b: summ(rows, den, b) for b in ["全部"] + RB} | {"N": n}
# —— 4. 同节日主玩法横向（单活动模型）——
ACTS = {"周年": [("开箱(首开)", "开箱线", "2026-09-04", 10), ("弹珠", "弹珠线", "2026-09-14", 7), ("扭蛋", "扭蛋线", "2026-09-14", 7),
                 ("开箱(复开)", "开箱线", "2026-09-21", 7), ("挖孔", "挖孔线", "2026-09-28", 7), ("寻宝", "寻宝线(外圈内圈)", "2026-09-28", 7)],
        "万圣": [("福箱", "福箱线", "2026-10-16", 10), ("猜酒杯", "猜酒杯线", "2026-10-26", 5), ("弹珠", "弹珠线", "2026-10-31", 7)],
        "黑五": [("福箱", "福箱线", "2026-11-13", 10), ("挖孔", "挖孔线", "2026-11-23", 7), ("钓鱼", "钓鱼线", "2026-11-25", 7), ("老虎机", "老虎机线", "2026-11-30", 7)]}
for fn in FE:
    ph = MP[fn]; s0 = dt.date.fromisoformat(ph[0][1]); s1 = dt.date.fromisoformat(ph[-1][1]) + dt.timedelta(days=ph[-1][2])
    for nm, ln, s, n in ACTS[fn] + [("大富翁(4期合并)", "大富翁线", ph[0][1], (s1 - s0).days)]:
        o = (dt.date.fromisoformat(s) - U[fn]["d0"]).days
        rows, den = window(fn, o, n, {ln})
        e = summ(rows, den); e.update(f=fn, act=nm, N=n, mid=summ(rows, den, "中R"), small=summ(rows, den, "小R"))
        gt["acts"].append(e)
# —— 5. 同一批玩家跨节日：上节大富翁买家这节去哪了 ——
def tot_line(fn, uid): return {ln: sum(dd.values()) for ln, dd in U[fn]["line"].get(uid, {}).items()}
for a, b in (("周年", "万圣"), ("万圣", "黑五")):
    prev = {uid for uid, l in U[a]["line"].items() if "大富翁线" in l}
    res = {}
    for rbk in ["全部"] + RB:
        P = [u for u in prev if rbk == "全部" or U[a]["rb"].get(u, "非R") == rbk]
        stay = [u for u in P if "大富翁线" in U[b]["line"].get(u, {})]
        gone = [u for u in P if u not in set(stay)]
        gone_fest = [u for u in gone if U[b]["line"].get(u)]
        gone_pay = [u for u in gone if U[b]["allpay"].get(u)]
        where = collections.Counter()
        for u in gone_fest:
            for ln, v in tot_line(b, u).items(): where[ln] += v
        ratio = lambda us: stt.median([sum(tot_line(b, u).values()) / sum(tot_line(a, u).values()) for u in us]) if us else None
        res[rbk] = dict(n=len(P), stay=len(stay) / len(P) if P else None, gone_fest=len(gone_fest) / len(P) if P else None,
                        gone_pay_nofest=(len(gone_pay) - len(gone_fest)) / len(P) if P else None, gone_nopay=(len(gone) - len(gone_pay)) / len(P) if P else None,
                        fest_ratio_stay=ratio(stay), fest_ratio_gone=ratio(gone_fest),
                        where={k: v / sum(where.values()) for k, v in where.most_common(6)} if where else {})
    gt["mono_cross"][f"{a}→{b}"] = res
# —— 输出 ——
def clean(o):
    if isinstance(o, dict): return {(" ".join(map(str, k)) if isinstance(k, tuple) else k): clean(v) for k, v in o.items() if k != "ids"}
    if isinstance(o, list): return [clean(x) for x in o]
    return o
json.dump(clean(gt), open(os.path.join(HERE, "gt2.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
P = lambda v: "—" if v is None else f"{v*100:.1f}%"
D = lambda a, b: "—" if a is None or b is None else f"{(a-b)*100:+.1f}pt"
R_ = lambda a, b: "—" if not a or not b else f"{(a/b-1)*100:+.0f}%"
L = ["# 逐周 / 逐期细拆（B 版含金量）· 同比 = 同位次上一节日，环比 = 同节日上一周（期）\n"]
for b in ["全部"] + RB:
    L.append(f"\n## 周层 · {b}\n\n| 周 | 付费率 | 环比 | 同比 | ARPPU | 环比 | 同比 | 付费天/周 | 含金量 | 环比 | 同比 | 1天收入占比 | 下周续付率 |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for fn in FE:
        for i in range(1, NW[fn] + 1):
            e = gt["week"][(fn, i)][b]; pw = gt["week"].get((fn, i - 1), {}).get(b)
            pf = FE[FE.index(fn) - 1] if fn != "周年" else None; py = gt["week"].get((pf, i), {}).get(b) if pf else None
            g = lambda k, x: x[k] if x else None
            L.append(f"| {fn} W{i} | {P(e['payrate'])} | {D(e['payrate'], g('payrate', pw))} | {D(e['payrate'], g('payrate', py))} | ${e['arppu']:.0f} | {R_(e['arppu'], g('arppu', pw))} | {R_(e['arppu'], g('arppu', py))} | {e['days']:.2f} | {e['Q']:.3f} | {D(e['Q'], g('Q', pw))} | {D(e['Q'], g('Q', py))} | {P(e['one'])} | {P(e.get('cont'))} |")
L.append("\n## 周层 · 按付费线（全部 R）：收入占比 / 买家 / 付费天 / 含金量\n")
for fn in FE:
    lines = sorted({k[2] for k in gt["week_line"] if k[0] == fn}, key=lambda ln: -sum(v["rev"] for k, v in gt["week_line"].items() if k[0] == fn and k[2] == ln))
    L.append(f"\n### {fn}\n\n| 线 | " + " | ".join(f"W{i}" for i in range(1, NW[fn] + 1)) + " |\n|---|" + "---|" * NW[fn])
    for ln in lines:
        cells = []
        for i in range(1, NW[fn] + 1):
            e = gt["week_line"].get((fn, i, ln))
            cells.append("—" if not e else f"{P(e['rev_share'])} · {e['u']}人 · {e['days']:.2f}天 · Q{e['Q']:.2f}")
        L.append(f"| {ln} | " + " | ".join(cells) + " |")
L.append("\n## 大富翁逐期（单活动模型）\n\n| 期 | 天 | 付费率 | 环比 | 同比 | 中R付费率 | 同比 | 小R付费率 | 同比 | ARPPU | 同比 | 付费天/期 | 含金量 | 环比 | 同比 | 1天收入占比 |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for fn in FE:
    for j, (ph, _, n) in enumerate(MP[fn]):
        e = gt["mono_phase"][(fn, ph)]; a = e["全部"]
        pw = gt["mono_phase"].get((fn, MP[fn][j - 1][0]))["全部"] if j else None
        pf = FE[FE.index(fn) - 1] if fn != "周年" else None; pyy = gt["mono_phase"].get((pf, MP[pf][j][0])) if pf else None
        py = pyy["全部"] if pyy else None; g = lambda k, x: x[k] if x else None
        L.append(f"| {fn} {ph} | {n} | {P(a['payrate'])} | {D(a['payrate'], g('payrate', pw))} | {D(a['payrate'], g('payrate', py))} | {P(e['中R']['payrate'])} | {D(e['中R']['payrate'], pyy['中R']['payrate'] if pyy else None)} | {P(e['小R']['payrate'])} | {D(e['小R']['payrate'], pyy['小R']['payrate'] if pyy else None)} | ${a['arppu']:.0f} | {R_(a['arppu'], g('arppu', py))} | {a['days']:.2f} | {a['Q']:.3f} | {D(a['Q'], g('Q', pw))} | {D(a['Q'], g('Q', py))} | {P(a['one'])} |")
L.append("\n## 大富翁 vs 同节日主玩法（单活动模型，同一把尺子）\n\n| 节日 | 玩法 | 天 | 付费率 | 买家 | ARPPU | 付费天 | 付费天/窗口天 | 含金量 | 中R付费率 | 中R含金量 | 小R付费率 | 1天收入占比 |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for e in gt["acts"]:
    L.append(f"| {e['f']} | {e['act']} | {e['N']} | {P(e['payrate'])} | {e['u']} | ${e['arppu']:.0f} | {e['days']:.2f} | {P(e['days']/e['N'])} | {e['Q']:.3f} | {P(e['mid']['payrate'])} | {('—' if e['mid']['Q'] is None else f'{e['mid']['Q']:.3f}')} | {P(e['small']['payrate'])} | {P(e['one'])} |")
L.append("\n## 同一批玩家：上节日大富翁买家，这节日去哪了（R = 上节日快照）\n\n| 跨节 | R | 人数 | 这节还买大富翁 | 不买大富翁但买别的节日包 | 只买非节日包 | 这节没付费 | 节日总额 本节/上节（中位·留存者） | 同（中位·转走者） | 转走者的钱去向 Top |\n|---|---|---|---|---|---|---|---|---|---|")
for k, res in gt["mono_cross"].items():
    for b, e in res.items():
        L.append(f"| {k} | {b} | {e['n']} | {P(e['stay'])} | {P(e['gone_fest'])} | {P(e['gone_pay_nofest'])} | {P(e['gone_nopay'])} | {'—' if e['fest_ratio_stay'] is None else f'{e['fest_ratio_stay']:.2f}'} | {'—' if e['fest_ratio_gone'] is None else f'{e['fest_ratio_gone']:.2f}'} | " + " / ".join(f"{ln} {v*100:.0f}%" for ln, v in list(e["where"].items())[:4]) + " |")
open(os.path.join(HERE, "细拆.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("ok")
