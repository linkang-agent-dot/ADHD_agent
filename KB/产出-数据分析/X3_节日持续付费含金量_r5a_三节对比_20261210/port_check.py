"""搬运效果预测检验（12-10）：P2 老活动的哪个指标，最能预测它搬到 X3 后的效果？
P2 侧（每个形式，按 T 级表的活动窗口算，2026-01-05 后的窗口）：T 级定级 / 窗口 ARPC / 日均 ARPC / 渗透（买家 ÷ 同窗全游戏付费）/ 含金量 B（N=窗口天数，无门控）/ 效果分（日均 ARPC × 含金量）
X3 侧（同形式在周年 / 万圣 / 黑五的模块窗口，至少 5 人付费的日子，空档 >2 天切轮）：效果分 / 日均 ARPC / 含金量
检验：已搬的共有形式上，P2 指标与 X3 结果的 Spearman ρ；再用最好的指标给未搬形式排序。→ port_check.json / port_check_output.txt"""
import json, os, collections, datetime as dt
def spear(a, b):
    def rank(v):
        o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
        while i < len(o):
            j = i
            while j < len(o) and v[o[j]] == v[o[i]]: j += 1
            for k in range(i, j): r[o[k]] = (i + j - 1) / 2
            i = j
        return r
    ra, rb = rank(a), rank(b); n = len(a); ma, mb = sum(ra) / n, sum(rb) / n
    c = sum((x - ma) * (y - mb) for x, y in zip(ra, rb)); d = (sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb)) ** .5
    return c / d if d else 0
HERE = os.path.dirname(os.path.abspath(__file__)); TD = r"C:\ADHD_agent\KB\方法论\P2_T级排行数据\20261209"
def w(k, N): return 1.0 if N == 1 else 1 + 6.5 * (k - 1) / (N - 1)
def Qof(per, N):  # per {uid: {x: amt}}
    R = sum(sum(p.values()) for p in per.values()); s = sum(sum(w(k, N) * p[x] for k, x in enumerate(sorted(p), 1)) for p in per.values())
    return s / (R * 7.5) if R else None, R
TIER = {}
for t, _, fs in [("T0","",["挖孔","猜酒杯"]),("T1","",["探宝(深海/云上)","弹珠GACHA","异族大富翁","老虎机","战车GACHA(万圣2026)"]),
                 ("T2","",["S300赛车","钓鱼","斗士抽奖","推币机","机甲GACHA","普通大富翁","掉落合成","贬值转盘"]),
                 ("T3","",["丰收农庄(黑五2026)","盖楼GACHA(黑五2026)","MJ8","海战棋","世界杯竞猜","幸运多重礼","节日皮肤GACHA","砍价","春节抽奖","节日宴会"]),
                 ("T4","",["超级全垒打(黑五2026)","全服福袋(黑五2026)","开箱(组队/强消耗)","一番赏","漫游竞速","RPG随机宝箱","装饰许愿","对对碰","强消耗券包/扭蛋","聚宝盆"]),
                 ("T1","",["省省卡","限时抢购"]),("T2","",["外显三件套","黑五满减/小额","团购","小额随机","返场买三赠一","预购连锁","送花礼包","黑五英雄专属","黑五英雄连锁"]),
                 ("T3","",["累充服务器礼包","每日礼包","掉落转付费","行军表情直售","头像框直售","集结奖励解锁","感恩节终极连锁","卡册族","自选周卡","返场限时抢购","行军特效直售","节日特惠卡","装饰兑换券"])]:
    for f in fs: TIER[f] = int(t[1])
# —— P2 ——
raw = json.load(open(os.path.join(HERE, "p2_raw.json"), encoding="utf-8"))
form_ud = collections.defaultdict(lambda: collections.defaultdict(collections.Counter)); day_payers = collections.defaultdict(set)
for wk, U in raw.items():
    m = dt.date.fromisoformat(wk)
    for uid, s in U.items():
        for x in s.split(","):
            d, f, a = x.split("|"); day = m + dt.timedelta(days=int(d) - 1); day_payers[day].add(uid)
            if f != "_": form_ud[f][uid][day] += float(a)
END = max(day_payers); P2 = collections.defaultdict(list)
for fn in ("p2_window_arpc_activity.json", "p2_window_arpc_pack.json"):
    for wdw in json.load(open(os.path.join(TD, fn), encoding="utf-8")):
        d1, d2 = dt.date.fromisoformat(wdw["d1"]), dt.date.fromisoformat(wdw["d2"])
        if d1 < dt.date(2026, 1, 5) or d2 > END: continue
        N = (d2 - d1).days + 1; payers = set().union(*(day_payers[d1 + dt.timedelta(days=i)] for i in range(N)))
        per = {u: {(d - d1).days + 1: a for d, a in dd.items() if d1 <= d <= d2} for u, dd in form_ud[wdw["f"]].items()}
        per = {u: p for u, p in per.items() if p}
        if len(per) < 30: continue
        Q, R = Qof(per, N)
        P2[wdw["f"]].append(dict(N=N, Q=Q, rev=R, tier_rev=wdw["rev"], arpc=R / len(payers), arpc_d=R / len(payers) / N, pen=len(per) / len(payers), eff=R / len(payers) / N * Q))
# —— X3 ——
xr = json.load(open(os.path.join(HERE, "raw.json"), encoding="utf-8")); xm = json.load(open(os.path.join(HERE, "raw_md.json"), encoding="utf-8"))
MAP = {"挖孔": {"周年": ["挖孔寻宝"], "黑五": ["深渊探宝(挖孔)"]},
       "弹珠GACHA": {"周年": ["弹珠直购连锁", "弹珠锚点"], "万圣": ["阿迪娜弹弹乐·连锁", "阿迪娜弹弹乐·锚点"]},
       "猜酒杯": {"万圣": ["船长的酒窖(猜酒杯)", "船长的酒窖·朗姆酒券锚点"]},
       "普通大富翁": {"周年": ["大富翁成就礼包", "大富翁罗盘连锁", "存钱罐", "航海抽奖券"], "万圣": ["航海之路·成就礼包", "航海之路·罗盘连锁", "航海之路·存钱罐", "航海之路·抽奖券"],
                   "黑五": ["航海之路·成就礼包", "航海之路·罗盘连锁", "航海之路·存钱罐", "航海之路·抽奖券"]},
       "钓鱼": {"黑五": ["钓鱼大师"]}, "老虎机": {"黑五": ["星璃老虎机·连锁", "星璃老虎机·锚点"]},
       "节日皮肤GACHA": {"周年": ["开箱豪礼连锁", "钥匙锚点"], "万圣": ["万圣福箱·连锁", "万圣福箱·钥匙锚点"], "黑五": ["黑五福箱·连锁", "黑五福箱·钥匙锚点"]},
       "强消耗券包/扭蛋": {"周年": ["扭蛋券礼包"], "万圣": ["万圣扭蛋机"]},
       "限时抢购": {"周年": ["限时抢购"], "万圣": ["限时抢购"], "黑五": ["限时抢购"]},
       "每日礼包": {"周年": ["每日礼包"], "万圣": ["万圣每日礼包"], "黑五": ["黑五每日礼包"]},
       "预购连锁": {"万圣": ["万圣预购"], "黑五": ["黑五预购"]}, "省省卡": {"黑五": ["黑五省省卡"]}, "团购": {"黑五": ["黑五团购"]},
       "卡册族": {"黑五": ["黑金鉴藏册"]}, "自选周卡": {"周年": ["节日周卡"]}}
X3 = collections.defaultdict(list)
for fn in ("周年", "万圣", "黑五"):
    payd = collections.defaultdict(set)
    for r in xr[fn]["orders"]:
        if float(r["a"]) > 0: payd[int(r["d"])].add(r["uid"])
    md = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    for r in xm[fn]:
        for x in r["s"].split(","):
            d, a = x.split(":"); md[r["ln"]][r["uid"]][int(d)] += float(a)
    for f, fm in MAP.items():
        if fn not in fm: continue
        ud = collections.defaultdict(collections.Counter)
        for m in fm[fn]:
            for u, dd in md[m].items():
                for d, a in dd.items(): ud[u][d] += a
        cnt = collections.Counter(d for dd in ud.values() for d, a in dd.items() if a > 0)
        act = sorted(d for d in cnt if cnt[d] >= 5); runs, cur = [], []
        for d in act:
            if cur and d - cur[-1] > 2: runs.append(cur); cur = []
            cur.append(d)
        if cur: runs.append(cur)
        for r in runs:
            o, N = r[0], r[-1] - r[0] + 1
            if N < 2: continue
            per = {u: {d - o + 1: a for d, a in dd.items() if o <= d < o + N and a > 0} for u, dd in ud.items()}; per = {u: p for u, p in per.items() if p}
            payers = set().union(*(payd[o + i] for i in range(N))); Q, R = Qof(per, N)
            X3[f].append(dict(f=fn, N=N, Q=Q, arpc_d=R / len(payers) / N, eff=R / len(payers) / N * Q, pen=len(per) / len(payers)))
avg = lambda xs, k: sum(x[k] for x in xs) / len(xs)
rows = []
for f in sorted(set(P2) | set(MAP)):
    p = P2.get(f, []); x = X3.get(f, [])
    rows.append(dict(form=f, tier=TIER.get(f), p2_n=len(p), x3_n=len(x),
                     **({f"p2_{k}": avg(p, k) for k in ("arpc", "arpc_d", "pen", "Q", "eff")} if p else {}),
                     **({f"x3_{k}": avg(x, k) for k in ("arpc_d", "Q", "eff", "pen")} if x else {})))
both = [r for r in rows if r["p2_n"] and r["x3_n"]]
L = [f"已搬且两边都有数据的形式：{len(both)} 个"]
preds = [("T 级定级（数字越小越好，取负号）", lambda r: -r["tier"]), ("P2 窗口 ARPC", lambda r: r["p2_arpc"]), ("P2 日均 ARPC", lambda r: r["p2_arpc_d"]),
         ("P2 渗透", lambda r: r["p2_pen"]), ("P2 含金量", lambda r: r["p2_Q"]), ("P2 效果分", lambda r: r["p2_eff"])]
res = {}
L.append("| P2 指标 \\ X3 结果 | X3 效果分 | X3 日均ARPC | X3 含金量 | X3 渗透 |\n|---|---|---|---|---|")
for nm, fx in preds:
    xs = [r for r in both if r["tier"] is not None]
    cells = [spear([fx(r) for r in xs], [r[k] for r in xs]) for k in ("x3_eff", "x3_arpc_d", "x3_Q", "x3_pen")]
    res[nm] = cells; L.append(f"| {nm} | " + " | ".join(f"{c:+.2f}" for c in cells) + " |")
L.append("\n| 形式 | T级 | P2 窗口数 | P2 窗口ARPC | P2 日均ARPC | P2 渗透 | P2 含金量 | P2 效果分 | X3 实例 | X3 效果分 | X3 日均ARPC | X3 含金量 |\n|---|---|---|---|---|---|---|---|---|---|---|---|")
for r in sorted(rows, key=lambda r: -(r.get("p2_eff") or 0)):
    g = lambda k, fmt: (fmt.format(r[k]) if k in r else "—")
    L.append(f"| {r['form']} | {'T'+str(r['tier']) if r['tier'] is not None else '—'} | {r['p2_n']} | {g('p2_arpc','${:.1f}')} | {g('p2_arpc_d','${:.2f}')} | {g('p2_pen','{:.1%}')} | {g('p2_Q','{:.3f}')} | {g('p2_eff','{:.3f}')} | {r['x3_n']} | {g('x3_eff','{:.3f}')} | {g('x3_arpc_d','${:.2f}')} | {g('x3_Q','{:.3f}')} |")
if __name__ == "__main__": json.dump({"rows": rows, "spearman": res}, open(os.path.join(HERE, "port_check.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
if __name__ == "__main__": open(os.path.join(HERE, "port_check_output.txt"), "w", encoding="utf-8").write("\n".join(L)); print("\n".join(L))
