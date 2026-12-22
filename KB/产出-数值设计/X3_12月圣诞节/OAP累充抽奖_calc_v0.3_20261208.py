# -*- coding: utf-8 -*-
"""OAP 累充抽奖 v0.3 数值复算（12-08 用户拍：不做累计抽数奖励；奖池 10 格不放回、抽一个灰一个、
不能重置；全活动每人最多 10 张券 = 10 抽，抽完池空即结束；只有单抽）。
运行：python -I OAP累充抽奖_calc_v0.3_20261208.py [输出文件]
口径同 v0.2：预算 = 黑五累计返利 - 5% x 门槛；金砖 = 现金；道具 = 钻石口径 / 20 折金砖等价；
2022 =「100 VIP点数」1 个 = 200 钻；52003 = 1000 钻。
精确算法：对「已抽格子集合」做 2^10 状态 DP，得到第 k 抽的精确期望（不是模拟）。
"""
import sys

TH = [100, 500, 1000, 3000, 5000, 10000, 15000, 20000, 40000, 60000, 80000, 100000]
BF_RW = [5, 20, 25, 100, 200, 500, 750, 750, 3000, 4000, 4000, 4000]
FUNNEL_A = [319, 296, 240, 178, 150, 112, 81, 65, 36, 18, 11, 8]
SCALE = 9 / 7
ROUND = 50
DIA_PER_GB = 20
SCHEDULES = {
    "A": [1, 1, 1, 1, 1, 1, 1, 1, 0, 1, 0, 1],
    "B逐档(12-08定稿)": [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0],
    "C前4+高档": [1, 1, 1, 1, 0, 0, 0, 1, 1, 2, 1, 1],
}
# (名称, 金砖, 钻石口径, 权重, 是否大奖)
POOL = [
    ("金砖x10", 10, 0, 3000, 0),
    ("100VIP点数(2022)x2", 0, 400, 2500, 0),
    ("钻石x600", 0, 600, 2000, 0),
    ("金砖x30", 30, 0, 1500, 0),
    ("万能传奇信物52003x1", 0, 1000, 1000, 0),
    ("金砖x60", 60, 0, 800, 0),
    ("钻石x2000", 0, 2000, 500, 0),
    ("万能传奇信物52003x3", 0, 3000, 300, 0),
    ("金砖x300", 300, 0, 100, 0),
    ("金砖x1500(大奖)", 1500, 0, 20, 1),
]
out = open(sys.argv[1], "w", encoding="utf-8") if len(sys.argv) > 1 else sys.stdout
P = lambda *a: print(*a, file=out)
N = len(POOL)
val = [g + d / DIA_PER_GB for _, g, d, _, _ in POOL]
gb = [p[1] for p in POOL]
wt = [p[3] for p in POOL]
V, VG = sum(val), sum(gb)

# 精确 DP：prob[S] = 已抽集合恰为 S 的概率
prob = {0: 1.0}
pos_ev = [0.0] * N; pos_gb = [0.0] * N
cell_pos = [[0.0] * N for _ in range(N)]  # cell_pos[i][k] = 格 i 在第 k+1 抽出的概率
for k in range(N):
    nxt = {}
    for S, p in prob.items():
        rem = [i for i in range(N) if not S >> i & 1]
        w = sum(wt[i] for i in rem)
        for i in rem:
            q = p * wt[i] / w
            pos_ev[k] += q * val[i]; pos_gb[k] += q * gb[i]; cell_pos[i][k] += q
            nxt[S | 1 << i] = nxt.get(S | 1 << i, 0) + q
    prob = nxt
cum = [sum(pos_ev[:t]) for t in range(N + 1)]
cumg = [sum(pos_gb[:t]) for t in range(N + 1)]

P(f"奖池 {N} 格，全池总值 {V:.0f} 金砖等价（真金砖 {VG}，道具 {V - VG:.0f}）")
P("格 | 奖励 | 价值 | 权重 | 第1抽出的概率 | 平均第几抽出 | 前5抽内出 | 第9~10抽出")
tw = sum(wt)
for i, (n, g, d, w, gr) in enumerate(POOL):
    avgpos = sum((k + 1) * cell_pos[i][k] for k in range(N))
    P(f"{i + 1} | {n} | {val[i]:.0f} | {w} | {w / tw:.1%} | {avgpos:.2f} | {sum(cell_pos[i][:5]):.1%} | {sum(cell_pos[i][8:]):.1%}")
P("第 k 抽期望价值：" + " ".join(f"{k + 1}:{e:.1f}" for k, e in enumerate(pos_ev)))
P("持 t 张券（抽 t 次）的期望累计：" + " ".join(f"{t}:{cum[t]:.0f}" for t in range(1, N + 1)))
P("其中真金砖：" + " ".join(f"{t}:{cumg[t]:.0f}" for t in range(1, N + 1)))

budget = [sum(BF_RW[:i + 1]) - TH[i] * 5 // 100 for i in range(len(TH))]
reach_only = [FUNNEL_A[i] - (FUNNEL_A[i + 1] if i + 1 < len(TH) else 0) for i in range(len(TH))]
for name, TK in SCHEDULES.items():
    assert sum(TK) == N
    rw, cg = [], 0
    for i in range(len(TH)):
        t = sum(TK[:i + 1])
        g = max(0, int((budget[i] - cum[t] - cg) // ROUND) * ROUND)
        rw.append(g); cg += g
    P(f"\n=== 券分配 {name}: {TK} ===")
    P("# | 门槛 | 本档金砖 本档券 | 累计金砖 累计券 | 券期望 | 合计实得 | 预算 | 合计率 | 黑五率 | 并行43~54叠加")
    cg = 0
    for i in range(len(TH)):
        cg += rw[i]; t = sum(TK[:i + 1]); cbf = sum(BF_RW[:i + 1]); tot = cg + cum[t]
        flag = "*超" if tot > budget[i] else ""
        P(f"{i + 1} | {TH[i]} | {rw[i]} {TK[i]} | {cg} {t} | {cum[t]:.0f} | {tot:.0f} | {budget[i]} | {tot / TH[i]:.1%}{flag} | {cbf / TH[i]:.2%} | {(tot + cbf) / TH[i]:.1%}")
    P(f"满档：档位金砖 {cg} + 全池 {V:.0f} = {cg + V:.0f}；并行满档 = 43~54 {sum(BF_RW)} + {cg + V:.0f} = {sum(BF_RW) + cg + V:.0f}"
      f"（{(sum(BF_RW) + cg + V) / TH[-1]:.1%}），其中真金砖 {sum(BF_RW) + cg + VG}")
    srt = sorted(val, reverse=True)
    P("退款敞口 期望/上限（按到达档位）：" + "; ".join(
        f"{TH[i]}:{sum(rw[:i + 1]) + cum[sum(TK[:i + 1])]:.0f}/{sum(rw[:i + 1]) + sum(srt[:sum(TK[:i + 1])]):.0f}" for i in range(len(TH))))
    tg = ti = tk = 0.0
    for i, n in enumerate(reach_only):
        n *= SCALE; t = sum(TK[:i + 1])
        tg += n * (sum(rw[:i + 1]) + cumg[t]); ti += n * (cum[t] - cumg[t]); tk += n * t
    P(f"9 天规模（推断）：真金砖 {tg:,.0f}≈${tg / 100:,.0f}；道具等价 {ti:,.0f}≈${ti / 100:,.0f}；发券 {tk:,.0f} 张")
