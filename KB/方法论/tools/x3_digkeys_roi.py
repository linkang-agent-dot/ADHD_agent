#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
x3_digkeys_roi.py -- X3 挖孔(ActvDigKeys / ContentID 8501) 关卡奖励 ROI 复算器

为什么要有这个工具（2026-09-18 feature/digkeys-coin-reward-swap 审查固化）：
挖孔 ROI 每次都被三件事绊倒，每次都现写脚本、每次都算出不同的数：

  1. 铲耗有三个口径，差到 2.7 倍。服务端 ActivityMeta.DigKeys.cs:164 实证
     「至少一件形状合法的宝藏摆放 且 全部挖出」= 通关，不需挖满棋盘 ⇒ 铲耗是期望值：
        宝石占格下界(运气最好) < 真实期望 < 可挖格全挖上界 < 满盘(含BlockedCells)
     71-80 段实测 700 / ? / 1715 / 1923。谁不声明口径，谁的 ROI 就没法对账。
  2. 无锚道具被静默记 0。x3_pack_rate_compare.UNIT 里没锚的道具算作 0 钻，
     主线 100 关有 28 关因此钻值=0 ⇒ 任何 ROI 数字都是下界，报出去必须带这句。
  3. 自选箱(UseEffect=20)按 max(选项) 不是 sum。8501003 max=6400钻 / sum=15900钻，
     误用 sum 高估 2.5 倍。见 memory x3-config-sibling-row-review 第21条。

用法:
  # 全段 ROI 表（三口径并列 + 无锚清单）
  python x3_digkeys_roi.py                         # 默认 C:/x3-project；或 --repo <x3-project worktree>
  （2026-09-23 默认仓已切 C:/x3-project；表路径 gdconfig/tsv/；禁用老仓 C:/x3/gdconfig 传进来会被拒 exit2）

  # 指定单铲价（默认同时出 @直售 与 @有效 两列）
  python x3_digkeys_roi.py --direct 0.20 --effective 0.1388

  # 逐关明细（抓「废关」：与相邻关差一个数量级的）
  python x3_digkeys_roi.py --per-level

  # 只看某段
  python x3_digkeys_roi.py --seg 71-80 --per-level

  # 手工补锚（无锚道具临时给个钻值，可多次）
  python x3_digkeys_roi.py --anchor 8501003=6400 --anchor 55101=300
"""
import argparse
import csv
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")

TOOLS = os.path.dirname(os.path.abspath(__file__))
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)

# ratified 钻石锚表（USD=500 钻）。别手搓单价 —— 见 x3_pack_rate_compare.py 顶部告警。
from x3_pack_rate_compare import UNIT as RATIFIED_UNIT, USD  # noqa: E402
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

DATA_ROW = 6                  # tsv 表头 6 行（行1-6），数据从第 7 行起
SELECTBOX_USE_EFFECT = "20"   # Item.UseEffect=20 ⇒ 自选箱，价值按 max(选项)


def read_tsv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f, delimiter="\t"))


def load(repo):
    def t(name):
        return read_tsv(os.path.join(RR.gdconfig_dir(repo), "tsv", name))
    return (
        t("Reward__Reward.tsv"),
        t("ActvDigKeys__ActvDigKeysLevel.tsv"),
        t("ActvDigKeys__ActvDigKeysTreasure.tsv"),
        t("Item__Item.tsv"),
    )


def reward_groups(reward_rows):
    """RewardID -> [(ItemID, Num), ...]"""
    g = {}
    for r in reward_rows[DATA_ROW:]:
        if len(r) > 5 and r[1].strip().isdigit():
            g.setdefault(r[1].strip(), []).append((r[3].strip(), int(r[5] or 0)))
    return g


def selectbox_values(item_rows, groups, unit):
    """UseEffect=20 的自选箱 -> max(选项钻值)。返回 {itemID: gems}"""
    out = {}
    for r in item_rows[DATA_ROW:]:
        if len(r) > 8 and r[7].strip() == SELECTBOX_USE_EFFECT:
            grp = r[8].strip().split("|")[0]
            opts = groups.get(grp, [])
            if opts:
                out[r[0].strip()] = max(unit.get(i, 0) * n for i, n in opts)
    return out


def treasure_cells(treasure_rows):
    """TreasureID -> 该宝物占几格（Shape 形如 r,c;r,c;...）"""
    out = {}
    for r in treasure_rows[DATA_ROW:]:
        if r and r[0].strip():
            out[r[0].strip()] = len([p for p in r[1].split(";") if p.strip()])
    return out


def shovel_models(lv_row, tcells):
    """一关的三个铲耗口径: (宝石下界, 可挖格上界, 满盘)"""
    cost = int(lv_row[3] or 0)
    full = int(lv_row[4] or 0) * int(lv_row[5] or 0)
    blocked = 0
    if len(lv_row) > 13 and lv_row[13].strip():
        blocked = len(json.loads(lv_row[13]))
    diggable = full - blocked
    gem_cells = 0
    if len(lv_row) > 11 and lv_row[11].strip():
        for ent in json.loads(lv_row[11]):
            tid = str(ent[0])
            num = ent[1] if len(ent) > 1 else 1
            gem_cells += tcells.get(tid, 0) * num
    return cost * gem_cells, cost * diggable, cost * full


def main():
    ap = argparse.ArgumentParser(
        description="X3 挖孔关卡奖励 ROI 复算（三铲耗口径 + 无锚显式化）")
    ap.add_argument("--repo", default=RR.DEFAULT_REPO, help="x3-project 仓根/worktree（默认 %(default)s）")
    ap.add_argument("--direct", type=float, default=0.20,
                    help="单铲直售价 USD（默认 0.20）")
    ap.add_argument("--effective", type=float, default=0.1388,
                    help="单铲有效价 USD（最优买法；BP 至尊轨改铲量会变，默认 0.1388）")
    ap.add_argument("--per-level", action="store_true", help="出逐关明细")
    ap.add_argument("--seg", help="只看某段，如 71-80")
    ap.add_argument("--anchor", action="append", default=[],
                    help="临时补锚 itemID=钻值，可重复")
    ap.add_argument("--level-type", default="1",
                    help="关卡类型（1=主线，2=奖励关…；默认 1）")
    args = ap.parse_args()

    rw, lv, tr, it = load(args.repo)
    unit = dict(RATIFIED_UNIT)
    for a in args.anchor:
        k, _, v = a.partition("=")
        unit[k.strip()] = float(v)

    groups = reward_groups(rw)
    tcells = treasure_cells(tr)

    # 自选箱自动按 max(选项) 补锚（仅当它本身没有 ratified 锚时）
    auto_used = {}
    for k, v in selectbox_values(it, groups, unit).items():
        if unit.get(k, 0) == 0 and v > 0:
            unit[k] = v
            auto_used[k] = v

    seg_lo = seg_hi = None
    if args.seg:
        a, _, b = args.seg.partition("-")
        seg_lo, seg_hi = int(a), int(b)

    rows = []
    noanchor = {}
    for r in lv[DATA_ROW:]:
        if len(r) < 14 or r[2].strip() != args.level_type:
            continue
        lvl = int(r[1])
        if seg_lo is not None and not (seg_lo <= lvl <= seg_hi):
            continue
        lo, up, fullb = shovel_models(r, tcells)
        items = groups.get(r[8].strip(), [])
        gems = sum(unit.get(i, 0) * n for i, n in items)
        for i, n in items:
            if unit.get(i, 0) == 0:
                noanchor.setdefault(i, []).append(lvl)
        rows.append((lvl, lo, up, fullb, gems))

    if auto_used:
        print("自动补锚（UseEffect=20 自选箱，按 max(选项)，非 sum）:")
        for k, v in sorted(auto_used.items()):
            print("  %s = %s 钻 ($%.2f)" % (k, format(v, ",.0f"), v / USD))
        print()

    def roi_block(sh, gems):
        v = gems / USD
        return (v / (sh * args.direct) if sh else 0.0,
                v / (sh * args.effective) if sh else 0.0)

    if args.per_level:
        print("%5s %9s %9s %10s %13s %13s" % (
            "关", "铲耗下界", "铲耗上界", "钻值", "ROI@直售上界", "ROI@有效上界"))
        for lvl, lo, up, fb, g in rows:
            d, e = roi_block(up, g)
            print("L%-4d %9d %9d %10s %13.2f %13.2f" % (
                lvl, lo, up, format(g, ",.0f"), d, e))
        print()

    segs = {}
    for lvl, lo, up, fb, g in rows:
        k = (lvl - 1) // 10 * 10 + 1
        a = segs.setdefault(k, [0, 0, 0, 0])
        a[0] += lo
        a[1] += up
        a[2] += fb
        a[3] += g

    print("单铲价: 直售 $%s  有效 $%s   钻石锚 %.0f 钻/$ (ratified)" % (
        args.direct, args.effective, USD))
    print("%9s %9s %9s %8s %10s %10s %10s" % (
        "段", "宝石下界", "可挖上界", "满盘", "钻值", "ROI@直售", "ROI@有效"))
    for k in sorted(segs):
        lo, up, fb, g = segs[k]
        d, e = roi_block(up, g)
        print("%4d-%-4d %9d %9d %8d %10s %10.2f %10.2f" % (
            k, k + 9, lo, up, fb, format(g, ",.0f"), d, e))

    TL = [sum(s[i] for s in segs.values()) for i in range(4)]
    d, e = roi_block(TL[1], TL[3])
    print("\n合计: 铲耗 宝石下界 %s / 可挖上界 %s / 满盘 %s" % (
        format(TL[0], ","), format(TL[1], ","), format(TL[2], ",")))
    print("      钻值 %s = $%s" % (format(TL[3], ",.0f"), format(TL[3] / USD, ",.2f")))
    print("      ROI@直售 %.2fx   ROI@有效 %.2fx   （按【可挖上界】口径）" % (d, e))
    print("\n[口径] 服务端 ActivityMeta.DigKeys.cs:164「宝石全挖出即通关，不需挖满棋盘」")
    print("   ⇒ 真实铲耗是期望值，落在 [宝石下界, 可挖上界] 之间。上表 ROI 用上界 = ROI 下界。")

    if noanchor:
        print("\n[无锚] %d 个道具钻值被记 0 ⇒ 以上 ROI 全是下界:" % len(noanchor))
        for i, lvls in sorted(noanchor.items()):
            s = ",".join("L%d" % x for x in lvls[:12])
            more = " …共%d关" % len(lvls) if len(lvls) > 12 else ""
            print("   %9s: %s%s" % (i, s, more))
        print("   补锚: --anchor <itemID>=<钻值>，或去 x3_pack_rate_compare.py 的 UNIT 加 ratified 锚")
    return 0


if __name__ == "__main__":
    sys.exit(main())
