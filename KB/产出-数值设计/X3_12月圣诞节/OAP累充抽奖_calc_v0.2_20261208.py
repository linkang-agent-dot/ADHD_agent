# -*- coding: utf-8 -*-
"""OAP 累充抽奖 v0.2 数值复算（12-08，用户拍：合计每档 -5pp / 低档纯券 / 不放外显）。
运行：python OAP累充抽奖_calc_v0.2_20261208.py [输出文件]   （Windows 控制台中文乱码时给输出文件）
口径：
- 预算 = 黑五累计返利 - 5% x 门槛（每段段率 -5pp 等价于每档累计 -5pp）；金砖 + 券期望 + 里程碑 合计不超预算。
- 低 4 档预算为 0，用户定「纯券」⇒ 每档 1 张券作为例外超支，后续档少发金砖抵回。
- 金砖=现金；道具折金砖等价 = 钻石口径 / 20（养成货架 ROI≈4，出处 小额随机转盘_数值_20261124/README.md §1）。
- 钻石 1；52003 = 1000（同上）；Item 2022 =「100 VIP点数」/个，VIP 点数 2 钻/点 ⇒ 2022 每个 200 钻（v0.1 误把 2022 当 1 点，已修）。
- 成本估算用黑五 gt_stage.json funnel.A（7 天）x 9/7，推断。
"""
import sys

TH = [100, 500, 1000, 3000, 5000, 10000, 15000, 20000, 40000, 60000, 80000, 100000]
BF_RW = [5, 20, 25, 100, 200, 500, 750, 750, 3000, 4000, 4000, 4000]
FUNNEL_A = [319, 296, 240, 178, 150, 112, 81, 65, 36, 18, 11, 8]
SCALE = 9 / 7
TICKETS = [1, 1, 1, 1, 1, 2, 2, 2, 8, 8, 8, 8]
ROUND = 50
DIA_PER_GB = 20
# (名称, 金砖, 钻石口径, 权重, 超级大奖)
POOL = [
    ("金砖x10", 10, 0, 3000, 0),
    ("金砖x30", 30, 0, 1800, 0),
    ("金砖x80", 80, 0, 600, 0),
    ("钻石x800", 0, 800, 2000, 0),
    ("万能传奇信物52003x1", 0, 1000, 1200, 0),
    ("100VIP点数(2022)x2", 0, 400, 1000, 0),
    ("金砖x200", 200, 0, 250, 0),
    ("万能传奇信物52003x5", 0, 5000, 100, 0),
    ("金砖x500", 500, 0, 40, 0),
    ("金砖x2000(超级大奖,每人限1)", 2000, 0, 10, 1),
]
MILE = [(11, "钻石x2000", 0, 2000), (27, "金砖x300", 300, 0)]

out = open(sys.argv[1], "w", encoding="utf-8") if len(sys.argv) > 1 else sys.stdout
P = lambda *a: print(*a, file=out)

W = sum(p[3] for p in POOL)
ev_gb = sum(p[1] * p[3] for p in POOL) / W
ev_it = sum(p[2] / DIA_PER_GB * p[3] for p in POOL) / W
ev = ev_gb + ev_it
P(f"奖池 权重{W} 单抽期望 {ev:.1f} 金砖等价（真金砖 {ev_gb:.1f} + 道具 {ev_it:.1f}）")
for n, g, d, w, s in POOL:
    v = g + d / DIA_PER_GB
    P(f"  {n:<26} 价值{v:>6.0f} 权重{w:>5} 概率{w / W:>6.2%} 贡献{v * w / W:>5.2f}")

budget = [sum(BF_RW[:i + 1]) - TH[i] * 5 // 100 for i in range(len(TH))]
rw, cg = [], 0
for i in range(len(TH)):
    ct = sum(TICKETS[:i + 1])
    mile = sum(m[2] + m[3] / DIA_PER_GB for m in MILE if m[0] <= ct)
    room = budget[i] - ct * ev - mile - cg
    g = max(0, int(room // ROUND) * ROUND)
    rw.append(g); cg += g
P("\n档位：门槛 | 本档金砖 本档券 | 累计金砖 累计券 里程碑 | 合计实得 预算(黑五-5pp) | 合计率 黑五率 | 并行43~54叠加率")
cg = 0
for i in range(len(TH)):
    cg += rw[i]; ct = sum(TICKETS[:i + 1]); cbf = sum(BF_RW[:i + 1])
    mile = sum(m[2] + m[3] / DIA_PER_GB for m in MILE if m[0] <= ct)
    tot = cg + ct * ev + mile
    P(f"{TH[i]:>7} | {rw[i]:>5} {TICKETS[i]:>3} | {cg:>6} {ct:>3} {mile:>4.0f} | {tot:>8.0f} {budget[i]:>6} | "
      f"{tot / TH[i]:>6.1%} {cbf / TH[i]:>6.1%} | {(tot + cbf) / TH[i]:>6.1%}")
P(f"满档：金砖 {cg}，券 {sum(TICKETS)} 张")

top_n = max(p[1] + p[2] / DIA_PER_GB for p in POOL if not p[4])
sup = max(p[1] for p in POOL if p[4])
nt = sum(TICKETS)
mile_all = sum(m[2] + m[3] / DIA_PER_GB for m in MILE)
P(f"\n单人退款敞口（满档）：期望 = 档位金砖 {cg} + 券 {nt}x{ev:.1f} + 里程碑 {mile_all:.0f} = {cg + nt * ev + mile_all:,.0f} 金砖等价")
P(f"理论上限（每抽出最高格，超级大奖每人 1 次）= 档位金砖 {cg} + {sup} + {nt - 1}x{top_n:.0f} + 里程碑 {mile_all:.0f} = "
  f"{cg + sup + (nt - 1) * top_n + mile_all:,.0f}")

reach_only = [FUNNEL_A[i] - (FUNNEL_A[i + 1] if i + 1 < len(TH) else 0) for i in range(len(TH))]
tg = ti = tk = 0.0
for i, n in enumerate(reach_only):
    n *= SCALE
    t = sum(TICKETS[:i + 1])
    tg += n * (sum(rw[:i + 1]) + t * ev_gb + sum(m[2] for m in MILE if m[0] <= t))
    ti += n * (t * ev_it + sum(m[3] for m in MILE if m[0] <= t) / DIA_PER_GB)
    tk += n * t
P(f"9 天规模（推断）：真金砖 {tg:,.0f}≈${tg / 100:,.0f}；道具等价 {ti:,.0f}≈${ti / 100:,.0f}；发券 {tk:,.0f} 张")
