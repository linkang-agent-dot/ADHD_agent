# -*- coding: utf-8 -*-
"""OAP 网页累充返利表：改档位/返利率后一键重算（默认参数＝FINAL v1.1（草案 §十二））。2026-10-23
用法：python oap_rebate_table.py [--tiers 1000,3000,...] [--rates 0.02,0.04,...]
输出：每档 门槛 / 实付美元（门槛含赠送、不含赠送两种）/ 本档返金砖 / 累计返金砖 / 折美元 / 累计返利占实付。
金砖包取自 Pack__GoldPrice（不限购的几档）；返金砖折美元按 105 金砖≈$1。
"""
import argparse

PACKS_WITH_BONUS = [(4.99, 550), (9.99, 1050), (19.99, 2100), (49.99, 5250), (99.99, 10500), (199.99, 21000)]
PACKS_BASE = [(4.99, 500), (9.99, 1000), (19.99, 2000), (49.99, 5000), (99.99, 10000), (199.99, 20000)]


def min_cost(target, packs):
    best = [0.0] + [float("inf")] * target
    for g in range(1, target + 1):
        best[g] = min(best[max(0, g - n)] + p for p, n in packs)
    return best[target]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tiers", default="1000,3000,5000,10000,20000,40000,60000,100000")
    ap.add_argument("--rates", default="0.05,0.05,0.10,0.10,0.15,0.15,0.20,0.20")
    a = ap.parse_args()
    tiers = [int(x) for x in a.tiers.split(",")]
    rates = [float(x) for x in a.rates.split(",")]
    assert len(tiers) == len(rates)
    print("| 档 | 门槛（金砖） | 实付·含赠送 | 实付·不含赠送 | 本段返利 | 本档返金砖 | 累计返金砖 | 累计≈美元 | 累计返利/实付(含赠送) |")
    print("|---|---|---|---|---|---|---|---|---|")
    prev = acc = 0
    for i, (t, r) in enumerate(zip(tiers, rates), 1):
        g = round((t - prev) * r)
        acc += g
        prev = t
        a1, a2 = min_cost(t, PACKS_WITH_BONUS), min_cost(t, PACKS_BASE)
        print(f"| {i} | {t:,} | ${a1:,.2f} | ${a2:,.2f} | {r:.0%} | {g:,} | {acc:,} | ${acc/105:,.2f} | {acc/105/a1:.1%} |")


if __name__ == "__main__":
    main()
