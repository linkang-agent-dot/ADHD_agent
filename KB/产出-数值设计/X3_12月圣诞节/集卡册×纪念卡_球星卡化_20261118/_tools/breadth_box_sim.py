# -*- coding: utf-8 -*-
"""纯广度收藏卡（12-01 用户定：不升档，重复全回收，回收分只换抽卡道具）——抽卡道具分层模拟。
一套 12 张 = 普通 6 / 稀有 4 / 传说 2；每个道具开 1 张（守 11-24「一箱只开 1 张」），同稀有度内均匀。
回收分：普 1 / 稀 4 / 传 15；回收分只能换 L1 补给包(10 分) / L2 典藏礼盒(40 分)。特卡概率只在 L3/L4 生效。
用法：python -X utf8 breadth_box_sim.py [局数]
"""
import random, sys, statistics as st

RAR = ["C"] * 6 + ["R"] * 4 + ["L"] * 2
IDX = {"C": range(0, 6), "R": range(6, 10), "L": range(10, 12)}
REC = {"C": 1, "R": 4, "L": 15}
BOX = {  # 名称, 价格$, 稀有度概率
    "L1": (0, {"C": .70, "R": .25, "L": .05}),
    "L2": (4.99, {"C": .55, "R": .42, "L": .03}),
    "L3": (19.99, {"C": 0, "R": .80, "L": .20}),
}
EXCH = {"L1": 10, "L2": 40}


def roll(box, own):
    if box == "L4":  # 至尊盒：必出传说（随机，可能重复）；两张传说都有了 → 改出一张还没有的卡；全有了出传说重复
        if all(own[i] for i in IDX["L"]):
            miss = [i for i in range(12) if not own[i]]
            if miss:
                return random.choice(miss)
        return random.choice(list(IDX["L"]))
    p = BOX[box][1]
    x = random.random(); acc = 0
    for r in ("C", "R", "L"):
        acc += p[r]
        if x < acc:
            return random.choice(list(IDX[r]))
    return random.choice(list(IDX["L"]))


def play(paid_box, free=28, cap_cash=5000):
    own = [0] * 12; pts = 0; cash = 0; opens = 0; recycled = 0
    def open_(b):
        nonlocal pts, opens, recycled
        i = roll(b, own); opens += 1
        if own[i]:
            pts += REC[RAR[i]]; recycled += 1
        own[i] = 1
    def spend_pts():
        nonlocal pts
        while pts >= EXCH["L2"] and not all(own[6:]):
            pts -= EXCH["L2"]; open_("L2")
        while pts >= EXCH["L1"] and not all(own[:6]):
            pts -= EXCH["L1"]; open_("L1")
    for _ in range(free):
        open_("L1")
    spend_pts()
    while not all(own) and paid_box and cash < cap_cash:
        if paid_box == "L4":
            cash += 99.99
        else:
            cash += BOX[paid_box][0]
        open_(paid_box); spend_pts()
        # 普通只有 L1 出：差普通时用回收分换 L1（上面已做），仍缺则买不到 → 继续买付费盒攒分
    return all(own), cash, opens, sum(own)


def loop_ratio():
    """全部已收录时，开 1 个道具平均回收多少分 ÷ 兑换价：<1 即无法自我循环。"""
    out = {}
    for b, price in EXCH.items():
        e = sum(BOX[b][1][r] * REC[r] for r in "CRL")
        out[b] = (e, price, e / price)
    return out


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    random.seed(7)
    print("循环比（全重复时 开1个→回收分/兑换价）:", {k: (round(e, 2), p, round(r, 3)) for k, (e, p, r) in loop_ratio().items()})
    r = [play(None) for _ in range(n)]
    print(f"只靠免费 28 个补给包 + 回收兑换：集齐率 {sum(x[0] for x in r)/n:.1%}，平均收录 {st.mean(x[3] for x in r):.1f}/12")
    for b in ("L2", "L3", "L4"):
        r = [play(b) for _ in range(n)]
        cs = sorted(x[1] for x in r)
        print(f"免费 28 + 只买 {b}：集齐现金 中位 ${cs[n//2]:.0f} / P75 ${cs[int(n*.75)]:.0f} / P90 ${cs[int(n*.9)]:.0f}")
