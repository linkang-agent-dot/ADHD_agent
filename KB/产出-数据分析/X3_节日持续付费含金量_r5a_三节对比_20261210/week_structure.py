"""P2 vs X3 节日周付费结构（12-10）。按节日开场对齐成 W1/W2/W3/W4，每周拆：
盘子（节日 ARPC / 付费率 / ARPPU / 含金量 B）、内容四类（GACHA 抽奖 / 进程玩法 / 直售礼包 / 宽入口小额 / 通行证·其他）的收入占比、付费率、含金量、
玩家周付费档（<$20 / 20-100 / 100-500 / 500+）收入占比、周内第几天的收入分布。
P2 节日段 = 日节日包收入 ≥ $8k 的连续日子（中间允许空 ≤2 天），整周不满 5 天的尾巴不计；世界杯期（日收入 3–6k）不算节日。
X3 = 周年 / 万圣 / 黑五 开场起每 7 天。→ week_structure.json / 周付费结构.md"""
import json, os, collections, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__))
def w(k, N=7): return 1 + 6.5 * (k - 1) / (N - 1)
CAT_P2 = {"GACHA抽奖": ["节日皮肤GACHA", "弹珠GACHA", "机甲GACHA", "战车GACHA(万圣2026)", "盖楼GACHA(黑五2026)", "老虎机", "斗士抽奖", "春节抽奖", "一番赏", "幸运多重礼", "贬值转盘", "RPG随机宝箱", "MJ8", "强消耗券包/扭蛋", "开箱(组队/强消耗)"],
          "进程玩法": ["挖孔", "普通大富翁", "异族大富翁", "探宝(深海/云上)", "猜酒杯", "钓鱼", "推币机", "掉落合成", "节日挖矿", "丰收农庄(黑五2026)", "海战棋", "S300赛车", "漫游竞速", "对对碰", "砍价", "世界杯竞猜", "节日宴会", "超级全垒打(黑五2026)", "全服福袋(黑五2026)", "装饰许愿", "聚宝盆", "赛跑通行(黑五2026)"],
          "宽入口小额": ["省省卡", "团购", "小额随机", "黑五满减/小额", "累充服务器礼包", "掉落转付费", "集结奖励解锁", "每日礼包"]}
def cat_p2(f):
    for c, fs in CAT_P2.items():
        if f in fs: return c
    return "通行证·其他" if f == "其他节日包" else "直售礼包"
def cat_x3(m):
    if any(k in m for k in ("通行证", "BP", "星光集结")): return "通行证·其他"
    if any(k in m for k in ("开箱豪礼", "钥匙锚点", "福箱", "弹珠", "弹弹乐", "老虎机", "扭蛋")): return "GACHA抽奖"
    if any(k in m for k in ("大富翁", "存钱罐", "航海", "挖孔", "深渊探宝", "酒窖", "钓鱼", "寻宝", "港湾之夜")): return "进程玩法"
    if any(k in m for k in ("每日礼包", "省省卡", "团购", "双倍券")): return "宽入口小额"
    return "直售礼包"
CATS = ["GACHA抽奖", "进程玩法", "直售礼包", "宽入口小额", "通行证·其他"]
def tier(x): return "<$20" if x < 20 else "$20-100" if x < 100 else "$100-500" if x < 500 else "$500+"
TIERS = ["<$20", "$20-100", "$100-500", "$500+"]
def stats(U):
    """U: {uid: [(day1..7, cat, form, amt)]}，cat None = 非节日"""
    payers = len(U); R = S = 0; buyers = 0; cs = {c: [0.0, 0, 0.0] for c in CATS}; ts = collections.Counter(); tb = collections.Counter(); dd = collections.Counter(); forms = collections.Counter()
    for v in U.values():
        p = collections.Counter(); pc = collections.defaultdict(collections.Counter)
        for d, c, f, a in v:
            if c: p[d] += a; pc[c][d] += a; dd[d] += a; forms[f] += a
        if not p: continue
        buyers += 1; r = sum(p.values()); R += r; S += sum(w(k) * p[x] for k, x in enumerate(sorted(p), 1)); ts[tier(r)] += r; tb[tier(r)] += 1
        for c, q in pc.items():
            cs[c][0] += sum(q.values()); cs[c][1] += 1; cs[c][2] += sum(w(k) * q[x] for k, x in enumerate(sorted(q), 1))
    return dict(payers=payers, buyers=buyers, rev=R, arpc=R / payers, payrate=buyers / payers, arppu=R / buyers, Q=S / (R * 7.5),
                cat={c: dict(share=v[0] / R, payrate=v[1] / payers, Q=(v[2] / (v[0] * 7.5) if v[0] else None), arpc=v[0] / payers) for c, v in cs.items()},
                tier_share={t: ts[t] / R for t in TIERS}, tier_buyers={t: tb[t] / payers for t in TIERS}, day_share={d: dd[d] / R for d in range(1, 8)},
                top_forms=[(f, a / R) for f, a in forms.most_common(4)])
weeks = collections.defaultdict(list)   # (proj, W) → [stats]
# —— P2 ——
raw = json.load(open(os.path.join(HERE, "p2_raw.json"), encoding="utf-8")); ud = collections.defaultdict(list); drev = collections.Counter()
for wk, U in raw.items():
    m = dt.date.fromisoformat(wk)
    for uid, s in U.items():
        for x in s.split(","):
            d, f, a = x.split("|"); day = m + dt.timedelta(days=int(d) - 1); ud[uid].append((day, f, float(a)))
            if f != "_": drev[day] += float(a)
days = sorted(set(d for v in ud.values() for d, _, _ in v)); hot = [d for d in days if drev[d] >= 8000]
segs, cur = [], []
for d in hot:
    if cur and (d - cur[-1]).days > 3: segs.append((cur[0], cur[-1])); cur = []
    cur.append(d)
if cur: segs.append((cur[0], cur[-1]))
seglist = []
for a, b in segs:
    n = (b - a).days + 1
    for i in range(n // 7 + (1 if n % 7 >= 5 else 0)):
        s0 = a + dt.timedelta(days=7 * i); U = {}
        for uid, v in ud.items():
            vv = [((d - s0).days + 1, None if f == "_" else cat_p2(f), f, x) for d, f, x in v if s0 <= d < s0 + dt.timedelta(days=7)]
            if vv: U[uid] = vv
        st = stats(U); st["label"] = f"P2 {a:%m-%d}段 W{i+1}"; weeks[("P2", min(i + 1, 4))].append(st); seglist.append(st["label"])
# —— X3 ——
xr = json.load(open(os.path.join(HERE, "raw.json"), encoding="utf-8")); xm = json.load(open(os.path.join(HERE, "raw_md.json"), encoding="utf-8"))
for fn, nw in (("周年", 4), ("万圣", 3), ("黑五", 3)):
    v_all = collections.defaultdict(list)
    for r in xr[fn]["orders"]:
        nf = float(r["a"]) - float(r["f"])
        if nf > 0.001: v_all[r["uid"]].append((int(r["d"]), None, "_", nf))
    for r in xm[fn]:
        for x in r["s"].split(","):
            d, a = x.split(":"); v_all[r["uid"]].append((int(d), cat_x3(r["ln"]), r["ln"], float(a)))
    for i in range(nw):
        U = {}
        for uid, v in v_all.items():
            vv = [(d - 7 * i + 1, c, f, a) for d, c, f, a in v if 7 * i <= d < 7 * i + 7 and a > 0]
            if vv: U[uid] = vv
        st = stats(U); st["label"] = f"X3 {fn} W{i+1}"; weeks[("X3", i + 1)].append(st)
def mean(xs, fx): xs = [fx(x) for x in xs if fx(x) is not None]; return sum(xs) / len(xs) if xs else None
P = lambda v: "—" if v is None else f"{v*100:.0f}%"
L = ["# P2 vs X3 节日周付费结构（各节日 / 各段按周序号取平均；P2 第 4 周及以后合并为 W4+）\n", f"P2 节日段 {len(segs)} 个，周 {len(seglist)} 个；X3 三节共 10 周。\n"]
L.append("## 1. 盘子\n\n| 周 | 节日 ARPC | 节日付费率 | ARPPU | 含金量 | 样本周数 |\n|---|---|---|---|---|---|")
for proj in ("P2", "X3"):
    for W in (1, 2, 3, 4):
        xs = weeks.get((proj, W))
        if xs: L.append(f"| {proj} W{W}{'+' if proj=='P2' and W==4 else ''} | ${mean(xs, lambda x: x['arpc']):.1f} | {P(mean(xs, lambda x: x['payrate']))} | ${mean(xs, lambda x: x['arppu']):.0f} | {mean(xs, lambda x: x['Q']):.3f} | {len(xs)} |")
for key, title in (("share", "2. 内容四类 · 收入占比"), ("payrate", "3. 内容四类 · 付费率（买这类的人 ÷ 全游戏付费）"), ("Q", "4. 内容四类 · 含金量"), ("arpc", "5. 内容四类 · 每付费玩家贡献 $（ARPC 拆分）")):
    L.append(f"\n## {title}\n\n| 周 | " + " | ".join(CATS) + " |\n|---|" + "---|" * len(CATS))
    for proj in ("P2", "X3"):
        for W in (1, 2, 3, 4):
            xs = weeks.get((proj, W))
            if not xs: continue
            cells = []
            for c in CATS:
                v = mean(xs, lambda x: x["cat"][c][key] if (key != "Q" or x["cat"][c]["share"] > 0.03) else None)
                cells.append("—" if v is None else (f"${v:.1f}" if key == "arpc" else f"{v:.3f}" if key == "Q" else P(v)))
            L.append(f"| {proj} W{W} | " + " | ".join(cells) + " |")
L.append("\n## 6. 玩家周付费档 · 收入占比 / 人数占全游戏付费\n\n| 周 | " + " | ".join(TIERS) + " |\n|---|" + "---|" * 4)
for proj in ("P2", "X3"):
    for W in (1, 2, 3, 4):
        xs = weeks.get((proj, W))
        if xs: L.append(f"| {proj} W{W} | " + " | ".join(f"{P(mean(xs, lambda x: x['tier_share'][t]))} / {P(mean(xs, lambda x: x['tier_buyers'][t]))}" for t in TIERS) + " |")
L.append("\n## 7. 周内第几天的收入分布\n\n| 周 | D1 | D2 | D3 | D4 | D5 | D6 | D7 |\n|---|---|---|---|---|---|---|---|")
for proj in ("P2", "X3"):
    for W in (1, 2, 3, 4):
        xs = weeks.get((proj, W))
        if xs: L.append(f"| {proj} W{W} | " + " | ".join(P(mean(xs, lambda x: x['day_share'][d])) for d in range(1, 8)) + " |")
L.append("\n## 8. 逐周明细（收入前 4 的形式）\n")
for (proj, W), xs in sorted(weeks.items()):
    for x in xs: L.append(f"- {x['label']}：ARPC ${x['arpc']:.1f} · 付费率 {P(x['payrate'])} · 含金量 {x['Q']:.3f} · " + " / ".join(f"{f} {s*100:.0f}%" for f, s in x["top_forms"]))
json.dump({f"{p} W{W}": v for (p, W), v in weeks.items()}, open(os.path.join(HERE, "week_structure.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
open(os.path.join(HERE, "周付费结构.md"), "w", encoding="utf-8").write("\n".join(L) + "\n"); print("\n".join(L[:60]))
