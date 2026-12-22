# -*- coding: utf-8 -*-
r"""X3 「这个礼包/奖励组里到底装了什么、值多少钱」逐条打印。

## 为什么要这个
`x3_pack_rate_compare.py` / `x3_pack_value_breakdown.py` 都是**道具驱动**的
（给道具 → 找哪些包在发它）。但做数值时更常见的方向是反的：
**给一堆 Pack ID / Reward 组 ID → 看里面装了什么、折钻多少、ROI 多少**。
以前每次都现写脚本，且反复踩同一批坑（Reward 行的 itemid 在 [3]、count 在 [5]，
不是 [3]/[4]），所以固化成工具。

## 用法
    python x3_pack_dump.py --branch origin/dev_festival pack 2026114 2026115      # 默认 --repo C:\x3-project
    python x3_pack_dump.py --branch origin/dev_festival reward 826341-826350
    （2026-09-23 默认已切 x3-project；老仓 C:/x3/gdconfig 及 gdcfg-* worktree 2026-09-22 起全禁用（连查询都不许）。读取走 x3_pack_rate_compare.load：
     带 --branch 自动回退到仓根 + gdconfig/tsv/ 前缀，传 x3-project\gdconfig 也不会再静默读到老仓。）
    python x3_pack_dump.py --repo <R> --branch <B> pack 2026114-2026117 --item 1240  # 顺带算某道具个/$

## 口径
- 折钻价用 x3_pack_rate_compare 的 UNIT 锚表（同一份，改锚只改那一处）。
- **无锚道具单列在「无锚」行**，不静默计 0 —— 免得低估（这条是被用户纠正出来的老账）。
- ROI = 折钻总值 ÷ (售价 × 500钻)。
"""
import argparse, sys, io, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_pack_rate_compare as C
sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def expand(args):
    out = []
    for a in args:
        if "-" in a and all(p.isdigit() for p in a.split("-", 1)):
            lo, hi = a.split("-", 1)
            out += [str(i) for i in range(int(lo), int(hi) + 1)]
        else:
            out.append(a)
    return out


def show(d, label, items, price=None, item_id=None):
    v, unk = C.value(d, items)
    body = C.desc(d, items) or "(空)"
    tail = ""
    if price:
        tail = " | $%.2f  ROI %.2f" % (price, v / (price * C.USD))
    if item_id:
        n = sum(float(x[5] or 0) for x in items if x[3] == item_id)
        if n:
            tail += "  [目标道具×%g%s]" % (n, ("  %.2f个/$" % (n / price)) if price else "")
    print("%-10s %-72s 折钻%-8.0f ≈$%-7.2f%s" % (label, body[:72], v, v / C.USD, tail))
    if unk:
        print("%-10s   ⚠ 无锚(未计入): %s" % ("", ", ".join(sorted(unk))))
    return v, unk


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["pack", "reward"])
    ap.add_argument("ids", nargs="+")
    ap.add_argument("--repo", default=C.RR.DEFAULT_REPO,
                    help="x3-project 仓根/worktree 根或其 gdconfig 目录（默认 C:/x3-project；老仓一律拒绝）")
    ap.add_argument("--branch", help="改读该分支（git show，仓根 + gdconfig/tsv/ 前缀）")
    ap.add_argument("--item", help="顺带统计这个道具的数量与个/$")
    a = ap.parse_args()
    d = C.load(a.repo, a.branch)
    total, allunk = 0.0, set()
    for i in expand(a.ids):
        if a.mode == "pack":
            p = d["pack"].get(i)
            if not p:
                print("%-10s (Pack 不存在)" % i); continue
            nm = p[2] if len(p) > 2 else ""
            print("── %s %s" % (i, nm))
            v, u = show(d, "  内容", C.contents(d, p), C.dollars(d, p), a.item)
        else:
            v, u = show(d, i, d["reward"].get(i, []), None, a.item)
        total += v; allunk |= u
    print("─" * 100)
    print("合计折钻 %.0f ≈ $%.2f" % (total, total / C.USD))
    if allunk:
        print("⚠ 全程无锚道具: %s" % ", ".join(sorted(allunk)))


if __name__ == "__main__":
    main()
