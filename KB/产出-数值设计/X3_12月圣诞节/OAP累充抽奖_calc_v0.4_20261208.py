# -*- coding: utf-8 -*-
"""OAP 累充抽奖 v0.4 数值复算（12-08 用户：前 10 档纯券、之后纯金砖、可加档、按最高返利 15% 重构）。
运行：python -I OAP累充抽奖_calc_v0.4_20261208.py [输出文件]
预算口径（替代 v0.3「每档比黑五累计低 5pp」）：每个门槛的累计返利率 <= 15%，满档约 = 15%。
累计价值 = 累计档位金砖 + 券期望。券期望用 v0.3 计法：持 t 张券全部抽完的精确期望（不放回，2^10 状态 DP）。
另列「均摊口径」= t x 全池/10 作参照（只报不卡）。
奖池 10 格、权重、价值口径（金砖=现金；道具=钻石/20；2022=200 钻；52003=1000 钻）与 v0.3 完全相同。
"""
import math
import sys

CAP = 0.15
# 新档位：(门槛, 本档券, 本档金砖)
TIERS = [
    (500, 1, 0), (1000, 1, 0), (2000, 1, 0), (3000, 1, 0), (5000, 1, 0),
    (8000, 1, 0), (10000, 1, 0), (15000, 1, 0), (20000, 1, 0), (30000, 1, 0),
    (40000, 0, 1600), (50000, 0, 1700), (60000, 0, 1800), (80000, 0, 3700), (100000, 0, 3950),
]
ORIG = {100, 500, 1000, 3000, 5000, 10000, 15000, 20000, 40000, 60000, 80000, 100000}
# 圣诞 43~54（同黑五 v1.2）门槛与本档金砖，用于并行叠加
BF_TH = [100, 500, 1000, 3000, 5000, 10000, 15000, 20000, 40000, 60000, 80000, 100000]
BF_RW = [5, 20, 25, 100, 200, 500, 750, 750, 3000, 4000, 4000, 4000]
FUNNEL_A = [319, 296, 240, 178, 150, 112, 81, 65, 36, 18, 11, 8]  # 黑五 7 天各档达成人数
SCALE = 9 / 7
# v0.3 定稿（分法 B）用于对比
V03 = dict(full=12350, rate=0.1235, par=0.297, gold=10100)
DIA_PER_GB = 20
POOL = [
    ("金砖x10", 10, 0, 3000), ("100VIP点数(2022)x2", 0, 400, 2500), ("钻石x600", 0, 600, 2000),
    ("金砖x30", 30, 0, 1500), ("万能传奇信物52003x1", 0, 1000, 1000), ("金砖x60", 60, 0, 800),
    ("钻石x2000", 0, 2000, 500), ("万能传奇信物52003x3", 0, 3000, 300), ("金砖x300", 300, 0, 100),
    ("金砖x1500(大奖)", 1500, 0, 20),
]
out = open(sys.argv[1], "w", encoding="utf-8") if len(sys.argv) > 1 else sys.stdout
P = lambda *a: print(*a, file=out)
N = len(POOL)
val = [g + d / DIA_PER_GB for _, g, d, _ in POOL]
gb = [p[1] for p in POOL]
wt = [p[3] for p in POOL]
V, VG = sum(val), sum(gb)

prob = {0: 1.0}
pos_ev = [0.0] * N; pos_gb = [0.0] * N
for k in range(N):
    nxt = {}
    for S, p in prob.items():
        rem = [i for i in range(N) if not S >> i & 1]
        w = sum(wt[i] for i in rem)
        for i in rem:
            q = p * wt[i] / w
            pos_ev[k] += q * val[i]; pos_gb[k] += q * gb[i]
            nxt[S | 1 << i] = nxt.get(S | 1 << i, 0) + q
    prob = nxt
cum = [sum(pos_ev[:t]) for t in range(N + 1)]
cumg = [sum(pos_gb[:t]) for t in range(N + 1)]
srt = sorted(val, reverse=True)
assert sum(t for _, t, _ in TIERS) == N

P(f"全池 {V:.0f}（真金砖 {VG}）；持 t 张券期望：" + " ".join(f"{t}:{cum[t]:.0f}" for t in range(1, N + 1)))
P("每张券的最低合规门槛（券期望/15%）：" + " ".join(f"{t}:{math.ceil(cum[t] / CAP)}" for t in range(1, N + 1)))


def bf_cum(x):
    return sum(r for th, r in zip(BF_TH, BF_RW) if th <= x)


P("\n# | 门槛 | ≈$ | 新/原 | 本档券 | 本档金砖 | 累计券 | 累计金砖 | 券期望 | 累计价值 | 累计返利率 | 均摊口径率 | 退款上限 | 并行43~54叠加")
ct = cg = 0
ok = True
for i, (th, tk, g) in enumerate(TIERS):
    ct += tk; cg += g
    tot = cg + cum[ct]
    rate = tot / th
    ok &= rate <= CAP + 1e-9
    flat = (cg + ct * V / N) / th
    upper = cg + sum(srt[:ct])
    par = (tot + bf_cum(th)) / th
    P(f"{i + 1} | {th:,} | {th // 100} | {'原' if th in ORIG else '新'} | {tk} | {g:,} | {ct} | {cg:,} | {cum[ct]:,.0f} | {tot:,.0f} | "
      f"{rate:.1%} | {flat:.1%} | {upper:,.0f} | {par:.1%}")
P(f"全部门槛累计返利率 <= 15%：{ok}")
full = cg + V
P(f"\n满档：档位金砖 {cg:,} + 全池 {V:,.0f} = {full:,.0f}（{full / TIERS[-1][0]:.2%}），真金砖 {cg + VG:,}；"
  f"退款敞口 期望 = 上限 = {full:,.0f}")
par_full = full + sum(BF_RW)
P(f"与 43~54 并行满档：{sum(BF_RW):,} + {full:,.0f} = {par_full:,.0f}（{par_full / 100000:.2%}）")
P(f"对比 v0.3：满档敞口 {V03['full']:,} → {full:,.0f}（+{full - V03['full']:,.0f}）；返利率 {V03['rate']:.2%} → {full / 1e5:.2%}"
  f"（+{(full / 1e5 - V03['rate']) * 100:.2f}pp）；并行 {V03['par']:.1%} → {par_full / 1e5:.2%}；档位金砖 {V03['gold']:,} → {cg:,}")


# 规模（推断）：用黑五各档达成人数，在新门槛上对数插值
def reach(x):
    pts = list(zip(BF_TH, FUNNEL_A))
    for (a, na), (b, nb) in zip(pts, pts[1:]):
        if a <= x <= b:
            f = (math.log(x) - math.log(a)) / (math.log(b) - math.log(a))
            return na + (nb - na) * f
    return FUNNEL_A[0] if x < BF_TH[0] else FUNNEL_A[-1]


R = [reach(th) for th, _, _ in TIERS]
only = [R[i] - (R[i + 1] if i + 1 < len(R) else 0) for i in range(len(R))]
tg = ti = tk_ = 0.0; ct = cg = 0
for i, (th, tk, g) in enumerate(TIERS):
    ct += tk; cg += g; n = only[i] * SCALE
    tg += n * (cg + cumg[ct]); ti += n * (cum[ct] - cumg[ct]); tk_ += n * ct
P(f"9 天规模（推断，新门槛人数按黑五漏斗对数插值）：真金砖 {tg:,.0f}≈${tg / 100:,.0f}；道具等价 {ti:,.0f}≈${ti / 100:,.0f}；发券 {tk_:,.0f} 张")
