# -*- coding: utf-8 -*-
"""OAP 累充抽奖 v0.1 数值复算（12-08）。改参数后重跑：python OAP累充抽奖_calc_20261208.py
口径：
- 门槛/返利都按基础金砖（不含网页 5% 赠送），与黑五 43~54 一致。
- 金砖=现金（100 金砖≈$1 购买力）；道具折金砖等价 = 钻石口径价值 / 20
  （现役养成货架 ROI≈4：$1 现金≈2000 钻石口径价值 ⇒ 1 金砖≈20 钻石口径。出处：小额随机转盘_数值_20261124/README.md §1）
- 道具钻石口径：钻石 1；52003 万能传奇信物 1000（同上 README §1，x3_pack_rate_compare UNIT）；VIP 点数 2（foundation $0.004/点）
- 外显（主城特效/高级主城皮）不计价（x3-numerical-design 护栏①：查不到不猜）。
- 成本估算用黑五回归 gt_stage.json funnel.A（11-23~30 七天各档达成人数）×9/7，属推断。
"""
TH = [100, 500, 1000, 3000, 5000, 10000, 15000, 20000, 40000, 60000, 80000, 100000]
BF_RATE = [5, 5, 5, 5, 10, 10, 15, 15, 15, 20, 20, 20]
BF_RW = [5, 20, 25, 100, 200, 500, 750, 750, 3000, 4000, 4000, 4000]
FUNNEL_A = [319, 296, 240, 178, 150, 112, 81, 65, 36, 18, 11, 8]
SCALE = 9 / 7
TICKETS = [1, 1, 1, 1, 1, 3, 3, 3, 10, 10, 10, 10]

DIA_PER_GB = 20
# (名称, 金砖, 钻石口径价值, 权重, 是否外显)
POOL = [
    ("金砖x20", 20, 0, 3000, 0),
    ("金砖x50", 50, 0, 1500, 0),
    ("金砖x100", 100, 0, 600, 0),
    ("钻石x1000", 0, 1000, 2000, 0),
    ("万能传奇信物52003x1", 0, 1000, 1300, 0),
    ("VIP点数x200", 0, 400, 1000, 0),
    ("金砖x200", 200, 0, 300, 0),
    ("万能传奇信物52003x5", 0, 5000, 200, 0),
    ("金砖x1000", 1000, 0, 40, 0),
    ("主城特效·寒冰飞剑9000118(永久)", 0, 0, 60, 1),
]
# 里程碑（累计抽数, 名称, 金砖, 钻石口径）
MILE = [(5, "信物x2", 0, 2000), (14, "钻石x3000", 0, 3000), (34, "金砖x500", 500, 0), (54, "高级主城皮(永久)", 0, 0)]


def seg(i):
    return TH[i] - (TH[i - 1] if i else 0)


def new_rw(low_mode):
    out = []
    for i in range(len(TH)):
        r = BF_RATE[i] - 5
        if r <= 0:
            r = 5 if low_mode == 2 else 0
        out.append(seg(i) * r // 100)
    return out


W = sum(p[3] for p in POOL)
ev_gb = sum(p[1] * p[3] for p in POOL) / W
ev_item = sum(p[2] / DIA_PER_GB * p[3] for p in POOL) / W
ev = ev_gb + ev_item
p_fx = sum(p[3] for p in POOL if p[4]) / W
print(f"pool weight={W} EV/抽={ev:.1f} 金砖等价（其中真金砖 {ev_gb:.1f} + 道具 {ev_item:.1f}）；特效单抽概率 {p_fx:.2%}")
for name, gb, dia, w, fx in POOL:
    v = gb + dia / DIA_PER_GB
    print(f"  {name:<24} 价值{v:>6.0f} 权重{w:>5} 概率{w / W:>6.2%} 期望贡献{v * w / W:>5.1f}")

for mode in (1, 2):
    rw = new_rw(mode)
    print(f"\n== 低档处理{'①纯券' if mode == 1 else '②保底5%'} 金砖合计 {sum(rw)} ==")
    cg = ct = cbf = 0
    for i in range(len(TH)):
        cg += rw[i]; ct += TICKETS[i]; cbf += BF_RW[i]
        mile = sum(m[2] + m[3] / DIA_PER_GB for m in MILE if m[0] <= ct)
        eff = (cg + ct * ev + mile) / TH[i]
        print(f"{TH[i]:>7} 段率{BF_RATE[i]}%→金砖{rw[i]:>5} 券{TICKETS[i]:>3} | 累计金砖{cg:>6} 券{ct:>3} 里程碑{mile:>5.0f} "
              f"| 金砖率{cg / TH[i]:>6.1%} 合计有效{eff:>6.1%} 黑五{cbf / TH[i]:>6.1%} 并行叠加{(cbf / TH[i] + eff):>6.1%}")
    # 成本估算
    reach_only = [FUNNEL_A[i] - (FUNNEL_A[i + 1] if i + 1 < len(FUNNEL_A) else 0) for i in range(len(TH))]
    tot_gb = tot_item = tot_tk = n_fx = 0.0
    n_skin = FUNNEL_A[-1] * SCALE
    for i, n in enumerate(reach_only):
        n *= SCALE
        g = sum(rw[:i + 1]); t = sum(TICKETS[:i + 1])
        mg = sum(m[2] for m in MILE if m[0] <= t); md = sum(m[3] for m in MILE if m[0] <= t)
        tot_gb += n * (g + t * ev_gb + mg)
        tot_item += n * (t * ev_item + md / DIA_PER_GB)
        tot_tk += n * t
        n_fx += n * (1 - (1 - p_fx) ** t)
    print(f"成本估算(9天,推断): 真金砖 {tot_gb:,.0f}≈${tot_gb / 100:,.0f}；道具金砖等价 {tot_item:,.0f}≈${tot_item / 100:,.0f}；"
          f"发券 {tot_tk:,.0f} 张；主城特效约 {n_fx:.0f} 件；高级主城皮约 {n_skin:.0f} 件")
bf_due = sum(FUNNEL_A[i] * BF_RW[i] for i in range(len(TH)))
print(f"\n对照：黑五 funnel.A 七天按档应返 {bf_due:,} 金砖（gt rebate.due_gold=482,815）")
