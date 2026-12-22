"""用线上已跑过的数据回验四个杠杆（12-10）→ validate_levers_output.txt
L1 新稀缺品：W2 及以后的周，当周新上了深坑（此前没出现过）vs 没上 → 周 ARPC 环比、大R（周 $500+）节日人均环比
L3 紧迫感：深坑实例上，大R首个付费日占比 与 大R付费日日均 的 ρ；窗口天数 与 大R日均 的 ρ
L4 中段促销：各节日同周的全游戏 ARPC / 付费率，以及促销的下一周
（L2 档位要查 iap 单价，单独 l2_ladder.py）"""
import json, os, collections, datetime as dt
from port_check import MAP, spear
import capacity as C
HERE = os.path.dirname(os.path.abspath(__file__)); L = []
DEEP = ["挖孔", "异族大富翁", "猜酒杯", "弹珠GACHA", "老虎机", "探宝(深海/云上)", "钓鱼", "推币机", "掉落合成", "机甲GACHA", "战车GACHA(万圣2026)", "节日皮肤GACHA", "斗士抽奖", "贬值转盘", "MJ8", "海战棋", "节日宴会"]
# —— P2 周序列：每段每周 ARPC、大R节日人均、本周出现的深坑 ——
raw = json.load(open(os.path.join(HERE, "p2_raw.json"), encoding="utf-8")); ud = collections.defaultdict(list); drev = collections.Counter()
for wk, U in raw.items():
    m = dt.date.fromisoformat(wk)
    for uid, s in U.items():
        for x in s.split(","):
            d, f, a = x.split("|"); day = m + dt.timedelta(days=int(d) - 1); ud[uid].append((day, f, float(a)))
            if f != "_": drev[day] += float(a)
hot = sorted(d for d in drev if drev[d] >= 8000); segs, cur = [], []
for d in hot:
    if cur and (d - cur[-1]).days > 3: segs.append((cur[0], cur[-1])); cur = []
    cur.append(d)
if cur: segs.append((cur[0], cur[-1]))
def wkstat(U):  # U {uid: [(f, amt)]}
    n = len(U); tot = sum(a for v in U.values() for _, a in v); fest = sum(a for v in U.values() for f, a in v if f != "_")
    big = [v for v in U.values() if sum(a for _, a in v) >= 500]
    forms = collections.Counter(); fb = collections.defaultdict(set)
    for uid, v in U.items():
        for f, a in v:
            if f in DEEP and a > 0: fb[f].add(uid); forms[f] += a
    return dict(n=n, arpc=fest / n, all=tot / n, big_fest=sum(a for v in big for f, a in v if f != "_") / max(1, len(big)), deep={f for f in fb if len(fb[f]) >= 30}, deep_rev=forms)
P2W = []
for a, b in segs:
    n = (b - a).days + 1; seen = set(); prev = None
    for i in range(n // 7 + (1 if n % 7 >= 5 else 0)):
        s0 = a + dt.timedelta(days=7 * i); s1 = s0 + dt.timedelta(days=7); U = collections.defaultdict(list)
        for uid, v in ud.items():
            for d, f, x in v:
                if s0 <= d < s1: U[uid].append((f, x))
        st = wkstat(U); new = st["deep"] - seen; seen |= st["deep"]
        if prev and i >= 1:
            newrev = sum(st["deep_rev"][f] for f in new) / st["n"]
            P2W.append(dict(lbl=f"{a:%m-%d} W{i+1}", new=sorted(new), newrev=newrev, d_arpc=st["arpc"] / prev["arpc"] - 1, d_big=st["big_fest"] / prev["big_fest"] - 1, d_all=st["all"] / prev["all"] - 1))
        prev = st
L.append("== L1 新稀缺品（P2，W2 及以后的周，和上一周比）")
for grp, xs in (("当周新上深坑", [w for w in P2W if w["new"]]), ("没有新深坑", [w for w in P2W if not w["new"]])):
    k = len(xs); f = lambda key: sorted(w[key] for w in xs)[k // 2]
    L.append(f"  {grp}：{k} 周 · 节日ARPC环比中位 {f('d_arpc'):+.0%} · 大R节日人均环比中位 {f('d_big'):+.0%} · 全游戏ARPC环比中位 {f('d_all'):+.0%} · 环比为正 {sum(w['d_arpc']>0 for w in xs)}/{k}")
L.append(f"  ρ(新深坑当周人均收入, 节日ARPC环比) = {spear([w['newrev'] for w in P2W], [w['d_arpc'] for w in P2W]):.2f}；ρ(…, 全游戏ARPC环比) = {spear([w['newrev'] for w in P2W], [w['d_all'] for w in P2W]):.2f}")
for w in P2W: L.append(f"    {w['lbl']}：新上 {','.join(w['new']) or '—'} · 节日ARPC {w['d_arpc']:+.0%} · 大R {w['d_big']:+.0%} · 全游戏 {w['d_all']:+.0%}")
# —— X3 周序列 ——
xr = json.load(open(os.path.join(HERE, "raw.json"), encoding="utf-8")); xm = json.load(open(os.path.join(HERE, "raw_md.json"), encoding="utf-8"))
L.append("== L1 / L4（X3 各周，和上一周比；新上 = 当周首次有 ≥30 人付费的深坑模块）")
for fn, nw in (("周年", 4), ("万圣", 3), ("黑五", 3)):
    m2f = {m: f for f, fm in MAP.items() if f in DEEP for m in fm.get(fn, [])}
    first = {}; cnt = collections.defaultdict(lambda: collections.defaultdict(set))
    for r in xm[fn]:
        f = m2f.get(r["ln"])
        if not f: continue
        for x in r["s"].split(","):
            d, a = x.split(":")
            if float(a) > 0: cnt[f][int(d) // 7].add(r["uid"])
    seen = set(); prev = None
    for i in range(nw):
        U = collections.defaultdict(lambda: [0.0, 0.0])
        for r in xr[fn]["orders"]:
            if 7 * i <= int(r["d"]) < 7 * i + 7: U[r["uid"]][0] += float(r["a"]); U[r["uid"]][1] += float(r["f"])
        n = len(U); arpc = sum(v[1] for v in U.values()) / n; al = sum(v[0] for v in U.values()) / n
        big = [v for v in U.values() if v[0] >= 500]; bf = sum(v[1] for v in big) / len(big); pr = sum(1 for v in U.values() if v[1] > 0) / n
        live = {f for f in cnt if len(cnt[f][i]) >= 30}; new = live - seen; seen |= live
        s = f"  {fn} W{i+1}：节日ARPC ${arpc:.1f} · 全游戏 ${al:.1f} · 节日付费率 {pr:.0%} · 大R节日人均 ${bf:.0f} · 新上 {','.join(sorted(new)) or '—'}"
        if prev: s += f" · 环比 节日 {arpc/prev[0]-1:+.0%} / 全游戏 {al/prev[1]-1:+.0%} / 大R {bf/prev[2]-1:+.0%}"
        L.append(s); prev = (arpc, al, bf)
# —— L3：深坑实例上 首日占比 vs 大R日均 ——
L.append("== L3 紧迫感（深坑实例，大R = 当周全游戏 ≥$500）")
inst = []
for (uid_wk_f) in []: pass
per = collections.defaultdict(lambda: collections.defaultdict(collections.Counter)); wt = collections.Counter()
for wk, U in raw.items():
    for uid, s in U.items():
        for x in s.split(","):
            d, f, a = x.split("|"); wt[(uid, wk)] += float(a)
            if f in DEEP: per[(wk, f)][uid][int(d)] += float(a)
for (wk, f), us in per.items():
    bigs = [dd for u, dd in us.items() if wt[(u, wk)] >= 500]
    if len(bigs) < 20: continue
    tot = sum(sum(d.values()) for d in bigs); nd = sum(len(d) for d in bigs)
    inst.append(("P2", f, sum(d[min(d)] for d in bigs) / tot, tot / nd, len(set(x for d in us.values() for x in d))))
for fn in ("周年", "万圣", "黑五"):
    tot_u = collections.Counter(); nd_ = xr[fn]["meta"]["days"]
    for r in xr[fn]["orders"]: tot_u[r["uid"]] += float(r["a"])
    for f, fm in MAP.items():
        if f not in DEEP or fn not in fm: continue
        us = collections.defaultdict(collections.Counter)
        for r in xm[fn]:
            if r["ln"] in fm[fn]:
                for x in r["s"].split(","):
                    d, a = x.split(":"); us[r["uid"]][int(d)] += float(a)
        bigs = [dd for u, dd in us.items() if tot_u[u] / nd_ * 7 >= 500 and sum(dd.values()) > 0]
        if len(bigs) < 20: continue
        tot = sum(sum(d.values()) for d in bigs); nd = sum(len(d) for d in bigs)
        days = set(x for d in us.values() for x in d)
        inst.append(("X3", f"{fn}{f}", sum(d[min(d)] for d in bigs) / tot, tot / nd, max(days) - min(days) + 1))
for src in ("P2", "X3", "全部"):
    xs = [i for i in inst if src == "全部" or i[0] == src]
    L.append(f"  {src}：{len(xs)} 个实例 · ρ(大R首日占比, 大R付费日日均) = {spear([i[2] for i in xs], [i[3] for i in xs]):.2f} · ρ(窗口天数, 大R日均) = {spear([i[4] for i in xs], [i[3] for i in xs]):.2f}")
open(os.path.join(HERE, "validate_levers_output.txt"), "w", encoding="utf-8").write("\n".join(L)); print("\n".join(L))
