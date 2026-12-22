# -*- coding: utf-8 -*-
"""周年庆 块B 批次12：Pack 让号 211109-211125 → 211126-211142

## 为什么要让
块A 和块B **同时**从基线 `Pack__Pack` 的 max（211108）+1 开始分配，各自占了 211109 起：
  - 块A：福箱连锁 ChainPack 711 = Pack **211109-211119**（11 档）
  - 块B：限时抢购 W1 **211109-211116** / W3 **211117-211124** + 拜访门头 **211125**（17 个）
⇒ **211109-211119 共 11 个正面撞车**。

**块B 让号**，理由：批次脚本可重放、改动是机械活；且**单方面搬走无条件安全**
（不管块A 动不动，块B 到 211126+ 都不会撞）。

## 根因与防复发
跟 Reward 行 id 那次一模一样：**两边都用「全表 max+1」，基线又相同 ⇒ 必然撞**。
Reward 行 id 我们已经分了段（块B 16103759-16104999 / 块A 16102000-16102999），
**但 Pack 没分段** —— 这是协议的漏项。已提议：
  - **块A：Pack 211109-211199**
  - **块B：Pack 211200-211299**（本次先搬到 211126-211142 解燃眉，长期按段位走）
判据同 [[workflow_x3_multiagent_worktree]]：**凡是「取全表 max+1」的表，并行时都必须先分段**。
除 Reward / Pack 外还要留意：ActvTask、ItemObtain、RuleTips、ChainPack、Item。

## 改哪些列
| 表 | 列 | 说明 |
|---|---|---|
| `Pack__Pack.tsv` | col0 ID | 211109-211125 → +17 |
| `Pack__Pack.tsv` | col13 Content | 指向同号 Reward 组，一起搬 |
| `Reward__Reward.tsv` | col1 RewardID | 同号奖励组一起搬 |
| `ActvFlashSale__ActvFlashSalePack.tsv` | col2 PackId | 引用方 |
| `ActvVisitPack__ActvVisitPack.tsv` | col2 PackID | 拜访门头包引用方 |
⚠️ Reward 的**行 id（col0）不动** —— 那是块B 段位 16103759-16104999 内的，没撞。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anniv_common import read, write, assert_reward_group_sane

OLD_LO, OLD_HI, DELTA = 211109, 211125, 17
remap = {str(i): str(i + DELTA) for i in range(OLD_LO, OLD_HI + 1)}


def shift(f, cols, label):
    lines = read(f)
    n = 0
    for i, ln in enumerate(lines):
        c = ln.split("\t")
        hit = False
        for col in cols:
            if len(c) > col and c[col] in remap:
                c[col] = remap[c[col]]
                hit = True
        if hit:
            lines[i] = "\t".join(c)
            n += 1
    if n:
        write(f, lines)
    print("  %-46s %d 行" % (label, n))
    return n


# 先确认目标段位真的空着（防又撞一次）
lines = read("Pack__Pack.tsv")
occupied = {ln.split("\t")[0] for ln in lines}
clash = [v for v in remap.values() if v in occupied]
assert not clash, "★目标段位已被占，不能搬: %s" % clash
print("目标段位 %d-%d 确认空闲 ✓\n" % (OLD_LO + DELTA, OLD_HI + DELTA))

total = 0
total += shift("Pack__Pack.tsv", [0, 13], "Pack__Pack (ID + Content)")
total += shift("Reward__Reward.tsv", [1], "Reward__Reward (RewardID 组号)")
total += shift("ActvFlashSale__ActvFlashSalePack.tsv", [2], "ActvFlashSalePack (PackId)")
total += shift("ActvVisitPack__ActvVisitPack.tsv", [2], "ActvVisitPack (PackID)")
print("共改 %d 行\n" % total)

# ---- 收工断言 ----
P = read("Pack__Pack.tsv")
left = [ln.split("\t")[0] for ln in P if ln.split("\t")[0] in remap]
assert not left, "★仍有旧号残留在 Pack 表: %s" % left
newp = sorted(int(ln.split("\t")[0]) for ln in P
              if ln.split("\t")[0].isdigit() and OLD_LO + DELTA <= int(ln.split("\t")[0]) <= OLD_HI + DELTA)
assert len(newp) == 17, "新段位 Pack 数不对: %d" % len(newp)
print("断言 · Pack 已全部搬到 %d-%d，共 %d 个，零旧号残留 ✓" % (newp[0], newp[-1], len(newp)))

R = read("Reward__Reward.tsv")
oldg = [ln.split("\t")[1] for ln in R if len(ln.split("\t")) > 1 and ln.split("\t")[1] in remap]
assert not oldg, "★Reward 仍有旧组号: %s" % sorted(set(oldg))
assert_reward_group_sane(R, {str(i) for i in range(OLD_LO + DELTA, OLD_HI + DELTA + 1)})
print("断言 · Reward 组号已搬完 + 三铁律仍成立 ✓")

# 引用方闭环复验：FlashSalePack / VisitPack 指的包都存在
packs = {ln.split("\t")[0] for ln in P}
bad = []
for ln in read("ActvFlashSale__ActvFlashSalePack.tsv"):
    c = ln.split("\t")
    if len(c) > 2 and c[0].isdigit() and c[1] in ("82051", "82061") and c[2] not in packs:
        bad.append(("FlashSalePack", c[0], c[2]))
for ln in read("ActvVisitPack__ActvVisitPack.tsv"):
    c = ln.split("\t")
    if len(c) > 2 and c[0] == "5608" and c[2] not in packs:
        bad.append(("VisitPack", c[0], c[2]))
assert not bad, "★引用方指向不存在的 Pack: %s" % bad
print("断言 · 抢购 16 档 + 拜访门头包的引用全部闭环 ✓")
print("\n⚠️ 收工必跑：anniv_scan.py + 本地 ExportTable.py（Pack→Reward 反查是业务级校验，只有导表能抓）")
