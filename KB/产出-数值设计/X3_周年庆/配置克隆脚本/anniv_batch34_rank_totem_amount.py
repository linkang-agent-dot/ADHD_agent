# -*- coding: utf-8 -*-
r"""周年庆 块A 批次34：福箱池全服榜「万能互动信物」按名次拍数量 3/2/2

## 用户 2026-08-27
「然后第一名的互动道具数量改为3，第2、3名改为2」

## 互动道具 = `1230` 万能互动信物（type=21）

## 改哪个榜 —— 2010 / 2012（福箱池1/2 全服积分排名）
判据：
1. 紧接批次33（删的头衔凭证正在 2010/2012 的组里），"然后"= 同一处的下一件；
2. 删凭证让头名变薄，给第一名补 1 个信物，逻辑自洽；
3. 2、3 名"改为 2"= 陈述目标状态（现值已是 2，核对不动）。

## ⚠️ 没动、但要报的第三个榜
`2014 活动-26周年庆-周年寻宝-抽奖排名`（组 62801-62805）现值 **1名=5 / 2名=3 / 3名=3**。
那是寻宝抽奖模块、不是福箱池，用户这句没指它 ⇒ **本批不动**，把现值报出去等拍板。
（若要一起拉齐 3/2/2，那榜是 5→3 / 3→2 / 3→2。）

## 本服榜 2011 / 2013 不涉及
组 62201-62208 / 62301-62308 全都没有 1230。

## 只改数量列，不加不删行
`c5` = 数量。行 ID / RewardID / DisplayOrder 全不动 ⇒ 不触发连号问题。
"""
import io
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
REPO = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniversary-20260824")


def T(n):
    return os.path.join(REPO, "tsv", n)


def read(p):
    with io.open(p, "r", encoding="utf-8", newline="") as f:
        return f.read().split("\n")


def write(p, lines):
    tmp = p + ".tmp"
    with io.open(tmp, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))
    os.replace(tmp, p)


GID_COL, ITEM_COL, NUM_COL = 1, 3, 5
TOTEM = "1230"
# 组 -> (名次描述, 目标数量)
TARGET = {
    "62211": ("榜2010 第1名", "3"),
    "62212": ("榜2010 第2名", "2"),
    "62213": ("榜2010 第3名", "2"),
    "62311": ("榜2012 第1名", "3"),
    "62312": ("榜2012 第2名", "2"),
    "62313": ("榜2012 第3名", "2"),
}
# 不动、只报现值
REPORT_ONLY = {"62801": "榜2014 第1名", "62802": "榜2014 第2名", "62803": "榜2014 第3名"}

p = T("Reward__Reward.tsv")
lines = read(p)

# ---------- 前置：每组恰好 1 行 1230 ----------
found = {}
for l in lines:
    f = l.split("\t")
    if len(f) > NUM_COL and f[GID_COL] in TARGET and f[ITEM_COL] == TOTEM:
        found.setdefault(f[GID_COL], []).append(f[0])
for g in TARGET:
    assert g in found, "组%s 里没有互动信物 %s 行" % (g, TOTEM)
    assert len(found[g]) == 1, "组%s 有 %d 行 1230（预期 1）" % (g, len(found[g]))

# ---------- 改数量 ----------
changed, same = [], []
for i, l in enumerate(lines):
    f = l.split("\t")
    if len(f) > NUM_COL and f[GID_COL] in TARGET and f[ITEM_COL] == TOTEM:
        desc, want = TARGET[f[GID_COL]]
        old = f[NUM_COL]
        if old == want:
            same.append((f[GID_COL], desc, old))
            continue
        f[NUM_COL] = want
        lines[i] = "\t".join(f)
        changed.append((f[GID_COL], desc, old, want))
write(p, lines)

# ---------- 反查（读盘） ----------
after = {}
for l in read(p):
    f = l.split("\t")
    if len(f) > NUM_COL and f[ITEM_COL] == TOTEM and f[GID_COL] in list(TARGET) + list(REPORT_ONLY):
        after[f[GID_COL]] = (f[0], f[NUM_COL])

print("== 批次34（福箱池全服榜 互动信物按名次拍量）==")
print("  互动道具 = %s 万能互动信物" % TOTEM)
print()
if changed:
    print("  改动 %d 处：" % len(changed))
    for g, desc, old, new in changed:
        print("     组%-7s %-14s %s → %s" % (g, desc, old, new))
if same:
    print("  已是目标值、未动 %d 处：" % len(same))
    for g, desc, v in same:
        print("     组%-7s %-14s = %s" % (g, desc, v))
print()
print("  反查(读盘)：")
for g, (desc, want) in sorted(TARGET.items()):
    rid, got = after[g]
    assert got == want, "组%s 反查 %s ≠ 目标 %s" % (g, got, want)
    print("     组%-7s %-14s 行%-10s 数量=%s ✅" % (g, desc, rid, got))

print()
print("  ⚠️ 未动、等拍板 —— 榜2014 活动-26周年庆-周年寻宝-抽奖排名：")
for g, desc in sorted(REPORT_ONLY.items()):
    rid, got = after.get(g, ("?", "?"))
    print("     组%-7s %-14s 现值=%s   （要拉齐 3/2/2 的话这里是 5→3 / 3→2 / 3→2）"
          % (g, desc, got))
print("""
  本服榜 2011 / 2013（海域排名）不涉及 —— 那些组本来就没有 1230。""")
