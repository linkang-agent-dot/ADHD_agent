"""W2/W3 大额定位活动「有没有拉到大R」（12-10）。同一周内按玩家当周全游戏付费分档：大R = $500+、中R = $100-500。
看每个深坑玩法：大R 渗透（大R 里买了它的比例）、大R 买家在它上面的人均花费 / P90 / 最高、占大R 当周钱包的比例、中R 渗透和人均。
P2 = 节日段内全部周的同形式（形式来自 T 级表）；X3 = 周年/万圣/黑五 W2-W3（第 7-20 天）的模块。→ deep_hit.json / deep_hit_output.txt"""
import json, os, collections, datetime as dt
from port_check import MAP
HERE = os.path.dirname(os.path.abspath(__file__))
DEEP = ["挖孔", "异族大富翁", "猜酒杯", "弹珠GACHA", "老虎机", "探宝(深海/云上)", "钓鱼", "推币机", "掉落合成", "机甲GACHA", "战车GACHA(万圣2026)", "普通大富翁", "节日皮肤GACHA"]
def pct(v, q): v = sorted(v); return v[min(len(v) - 1, int(q * len(v)))] if v else 0
acc = collections.defaultdict(lambda: dict(big=0, mid=0, big_b=[], mid_b=[], big_wallet=0.0, weeks=set()))
def feed(key, wk, users):   # users: {uid: (total, {form: amt})}
    for uid, (t, fm) in users.items():
        if t < 100: continue
        for f in set(list(fm) + [None]):
            pass
    forms = set(f for _, fm in users.values() for f in fm)
    for f in forms:
        a = acc[(key, f)]; a["weeks"].add(wk)
        for uid, (t, fm) in users.items():
            if t >= 500:
                a["big"] += 1; a["big_wallet"] += t
                if fm.get(f, 0) > 0: a["big_b"].append(fm[f])
            elif t >= 100:
                a["mid"] += 1
                if fm.get(f, 0) > 0: a["mid_b"].append(fm[f])
# —— P2 ——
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
for a, b in segs:
    n = (b - a).days + 1
    for i in range(n // 7 + (1 if n % 7 >= 5 else 0)):
        s0 = a + dt.timedelta(days=7 * i); s1 = s0 + dt.timedelta(days=7); U = {}
        for uid, v in ud.items():
            t = 0.0; fm = collections.Counter()
            for d, f, x in v:
                if s0 <= d < s1:
                    t += x
                    if f in DEEP: fm[f] += x
            if t > 0: U[uid] = (t, fm)
        # 只统计该周真的开了的形式（买家 ≥30）
        live = {f for f in DEEP if sum(1 for _, fm in U.values() if fm.get(f, 0) > 0) >= 30}
        feed("P2", f"{s0}", {u: (t, {f: x for f, x in fm.items() if f in live}) for u, (t, fm) in U.items()})
# —— X3 ——
xr = json.load(open(os.path.join(HERE, "raw.json"), encoding="utf-8")); xm = json.load(open(os.path.join(HERE, "raw_md.json"), encoding="utf-8"))
for fn in ("周年", "万圣", "黑五"):
    m2f = {m: f for f, fm in MAP.items() if f in DEEP for m in fm.get(fn, [])}
    tot = collections.defaultdict(lambda: collections.Counter()); fm_d = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    for r in xr[fn]["orders"]: tot[r["uid"]][int(r["d"])] += float(r["a"])
    for r in xm[fn]:
        f = m2f.get(r["ln"])
        if not f: continue
        for x in r["s"].split(","):
            d, a = x.split(":"); fm_d[r["uid"]][f][int(d)] += float(a)
    for i in (1, 2):
        U = {}
        for uid, dd in tot.items():
            t = sum(v for d, v in dd.items() if 7 * i <= d < 7 * i + 7)
            fm = {f: sum(v for d, v in q.items() if 7 * i <= d < 7 * i + 7) for f, q in fm_d[uid].items()}
            if t > 0: U[uid] = (t, {f: v for f, v in fm.items() if v > 0})
        live = {f for f in DEEP if sum(1 for _, fm in U.values() if fm.get(f, 0) > 0) >= 30}
        feed(f"X3 W{i+1}", f"{fn}W{i+1}", {u: (t, {f: x for f, x in fm.items() if f in live}) for u, (t, fm) in U.items()})
L = ["| 来源 | 形式 | 开的周数 | 大R渗透 | 大R买家人均 | 大R P90 | 大R最高 | 占大R钱包 | 中R渗透 | 中R买家人均 |", "|---|---|---|---|---|---|---|---|---|---|"]
out = []
for (key, f), a in sorted(acc.items(), key=lambda kv: (kv[0][0], -(sum(kv[1]["big_b"]) / max(1, kv[1]["big_wallet"])))):
    if not a["big"]: continue
    r = dict(src=key, form=f, weeks=len(a["weeks"]), big_pen=len(a["big_b"]) / a["big"], big_avg=sum(a["big_b"]) / max(1, len(a["big_b"])), big_p90=pct(a["big_b"], .9),
             big_max=max(a["big_b"] or [0]), wallet=sum(a["big_b"]) / a["big_wallet"], mid_pen=len(a["mid_b"]) / max(1, a["mid"]), mid_avg=sum(a["mid_b"]) / max(1, len(a["mid_b"])))
    out.append(r)
    L.append(f"| {key} | {f} | {r['weeks']} | {r['big_pen']:.0%} | ${r['big_avg']:.0f} | ${r['big_p90']:.0f} | ${r['big_max']:.0f} | {r['wallet']:.1%} | {r['mid_pen']:.0%} | ${r['mid_avg']:.0f} |")
json.dump(out, open(os.path.join(HERE, "deep_hit.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(os.path.join(HERE, "deep_hit_output.txt"), "w", encoding="utf-8").write("\n".join(L)); print("\n".join(L))
