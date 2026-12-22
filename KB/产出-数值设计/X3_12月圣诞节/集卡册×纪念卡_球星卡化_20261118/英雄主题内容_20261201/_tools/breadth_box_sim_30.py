# -*- coding: utf-8 -*-
"""英雄主题收藏卡（12-01）数值重算。沿用 ../../_tools/breadth_box_sim.py 的口径：纯广度、不升档、一箱开 1 张、
重复卡转回收分、回收分只换 L1 补给包 / L2 典藏礼盒；特卡不进回收、不影响集齐。
新增可选规则 dedupe=付费盒（L2/L3/L4）在抽中的稀有度内优先给未拥有的卡（同稀有度去重，需服务端新开箱逻辑）。
用法：python -X utf8 breadth_box_sim_30.py [局数]  → 打印对比表，并写 _sim_result.json
"""
import random, sys, json, os, statistics as st

PRICE = {"L1": 0, "L2": 4.99, "L3": 19.99, "L4": 99.99}

def make(nc, nr, nl, box, rec, exch, free, dedupe, l4cap=5, price=None, free_l3=0):
    return dict(n=(nc, nr, nl), box=box, rec=rec, exch=exch, free=free, dedupe=dedupe, l4cap=l4cap,
                price=price or PRICE, free_l3=free_l3)

def simulate(cfg, strat, rng, cap_cash=8000):
    nc, nr, nl = cfg["n"]; N = nc + nr + nl
    idx = {"C": list(range(nc)), "R": list(range(nc, nc + nr)), "L": list(range(nc + nr, N))}
    rar = ["C"] * nc + ["R"] * nr + ["L"] * nl
    own = [0] * N; st_ = dict(pts=0, cash=0.0, opens=0, l4=0)
    def pick(r, paid):
        pool = idx[r]
        if paid and cfg["dedupe"]:
            miss = [i for i in pool if not own[i]]
            if miss: return rng.choice(miss)
        return rng.choice(pool)
    def open_(b, paid):
        st_["opens"] += 1
        if b == "L4":
            if all(own[i] for i in idx["L"]):
                miss = [i for i in range(N) if not own[i]]
                i = rng.choice(miss) if miss else rng.choice(idx["L"])
            else:
                i = pick("L", True)
        else:
            x = rng.random(); acc = 0; r = "L"
            for k in ("C", "R", "L"):
                acc += cfg["box"][b][k]
                if x < acc: r = k; break
            i = pick(r, paid)
        if own[i]: st_["pts"] += cfg["rec"][rar[i]]
        own[i] = 1
    def spend():
        while st_["pts"] >= cfg["exch"]["L2"] and not all(own[nc:]):
            st_["pts"] -= cfg["exch"]["L2"]; open_("L2", False)
        while st_["pts"] >= cfg["exch"]["L1"] and not all(own[:nc]):
            st_["pts"] -= cfg["exch"]["L1"]; open_("L1", False)
    for _ in range(cfg["free"]): open_("L1", False)
    for _ in range(cfg["free_l3"]): open_("L3", True)   # 免费渠道给的珍藏盒（任务/里程碑），同样吃去重
    spend()
    while not all(own) and strat and st_["cash"] < cap_cash:
        b = strat
        if strat == "MIX":  # 先买满至尊盒限购，再买珍藏盒；只差普通时买典藏礼盒
            if not all(own[nc:]):
                b = "L4" if st_["l4"] < cfg["l4cap"] else "L3"
            else:
                b = "L2"
        if b == "L4": st_["l4"] += 1
        st_["cash"] += cfg["price"][b]; open_(b, True); spend()
    return all(own), st_["cash"], st_["opens"], sum(own)

def loop_ratio(cfg):
    return {b: round(sum(cfg["box"][b][r] * cfg["rec"][r] for r in "CRL") / cfg["exch"][b], 3) for b in cfg["exch"]}

def run(name, cfg, n, seed=7):
    rng = random.Random(seed); out = {"name": name, "loop": loop_ratio(cfg)}
    r = [simulate(cfg, None, rng) for _ in range(n)]
    out["free_only"] = round(sum(x[0] for x in r) / n, 3); out["free_avg_own"] = round(st.mean(x[3] for x in r), 1)
    for s in ("L2", "L3", "L4", "MIX"):
        r = [simulate(cfg, s, rng) for _ in range(n)]
        cs = sorted(x[1] for x in r)
        out[s] = dict(med=round(cs[n // 2]), p75=round(cs[int(n * .75)]), p90=round(cs[int(n * .9)]), opens_med=sorted(x[2] for x in r)[n // 2])
    return out

BOX12 = {"L1": {"C": .70, "R": .25, "L": .05}, "L2": {"C": .55, "R": .42, "L": .03}, "L3": {"C": 0, "R": .80, "L": .20}}
REC = {"C": 1, "R": 4, "L": 15}; EXCH = {"L1": 10, "L2": 40}
BOX30 = {"L1": {"C": .70, "R": .25, "L": .05}, "L2": {"C": .55, "R": .40, "L": .05}, "L3": {"C": 0, "R": .85, "L": .15}}
P30 = {"L1": 0, "L2": 1.99, "L3": 4.99, "L4": 29.99}   # 推荐价：一箱仍只开 1 张，单张价随张数 12→30 下调
CASES = [
    ("A0 v7·12张（现行基线）", make(6, 4, 2, BOX12, REC, EXCH, 28, False)),
    ("A1 30张·盒子/价格都不改·免费60", make(10, 10, 10, BOX12, REC, EXCH, 60, False)),
    ("A2 30张·只加同档去重·价格不改·免费60", make(10, 10, 10, BOX30, REC, EXCH, 60, True)),
    ("A3 ⭐30张·同档去重+降价·免费60", make(10, 10, 10, BOX30, REC, EXCH, 60, True, price=P30)),
    ("A4 30张·A3+里程碑送3个珍藏盒", make(10, 10, 10, BOX30, REC, EXCH, 60, True, price=P30, free_l3=3)),
    ("B1 2×15·每期·盒子/价格都不改·免费30", make(5, 5, 5, BOX12, REC, EXCH, 30, False)),
    ("B2 ⭐2×15·每期·同档去重+降价·免费30", make(5, 5, 5, BOX30, REC, EXCH, 30, True, price=P30)),
    ("B3 2×15·每期·B2+里程碑送2个珍藏盒", make(5, 5, 5, BOX30, REC, EXCH, 30, True, price=P30, free_l3=2)),
]

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    res = [run(nm, c, n) for nm, c in CASES]
    for o in res:
        print(f'\n## {o["name"]}  循环比 {o["loop"]}  只靠免费集齐 {o["free_only"]:.1%}（平均收录 {o["free_avg_own"]}）')
        for s in ("L2", "L3", "L4", "MIX"):
            v = o[s]; print(f'  只买{s:<3}: 中位 ${v["med"]:>5} / P75 ${v["p75"]:>5} / P90 ${v["p90"]:>5}  开卡中位 {v["opens_med"]}')
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_sim_result.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
