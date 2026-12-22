# -*- coding: utf-8 -*-
r"""周年庆 块A 批次28：巡航通行证 $19.99 至尊档砍罗盘投放（用户 2026-08-26 指定）

## 用户原话
「巡航通行证19.99砍点罗盘投放，砍1/3把，第二档的罗盘从5改为2这样」
确认口径：**至尊档($19.99)的第2格**、**两期一起**（W1-W2 组163 + W3-W4 组164）。

## 改前的实况（先查清再动，别照印象）
`ActvBattlePassScore__BattlePassScoreReward` 组 163/164 各 20 级，三条轨：
| 轨 | 列 | 航海罗盘(1057) 总量 |
|---|---|---|
| 免费 | c4 FreeReward | 20 |
| 进阶 $9.99 (Pack 130057) | c5 AdvanceReward | 35 |
| **至尊 $19.99 (Pack 130058)** | c6 SuperReward | **170** |
| 合计 | | **225** |

至尊档的结构（**一个奖励组内有两行**，界面上显示成两格）：
- 14 个组（Lv1/2/3/5/6/8/9/11/12/14/15/17/18/20）= `罗盘×5` + `罗盘×5`
- 6 个组（Lv4/7/10/13/16/19）= `罗盘×5` + `钻石×N`
⇒ 170 = 14组×2行×5 (140) + 6组×1行×5 (30)

🪤 **第一版我踩的坑**：把 14 个组的**两行都**改成 2，至尊掉到 128（-42 过头）。
根因是我先按「组内第 2 行」定位、又误以为组里只有一行罗盘，两个认知打架。
⇒ 本版定位改成显式的「组内**第二行罗盘**」，并断言组内恰好两行罗盘、第一行保持 5。

⚠️ 与马戏 149 **1:1 完全一致**（也是 20/35/170=225）——**不是换皮加码**，
原本就这么投，本次是主动下调。

## 本批只改「组内第二行罗盘」的那 14 个组：5 → 2
- 至尊档：170 → **128**（14组×(5+2)=98 + 6组×5=30）
- 全量：225 → **183**（-42，降 18.7%）
- 两期共 **28 处** Reward 行（每期 14）

## ★ 为什么可以就地改、不用整组重建
逐个查过：这 28 处对应的 28 个奖励组（62541-62560 / 62641-62660 里的那些）
**在 BattlePassScoreReward 全表的引用次数都是 1（独占）** ⇒ 改它不会波及别处。
（若有共用就必须整组重建追加到文件末尾 —— 见批次18/20 的教训。）
改的是 `Reward` 表对应行的**数量列 c5**，不动行 id、不动 c14 DisplayOrder，
所以不触发「行 id 组内连续」那条约束。

## ⏸ 距离「砍 1/3」还差多少（据实说明，不自行加码）
砍 1/3 的目标是 225 → 150（-75）。本批 -42 到 183，**降幅 18.7%，约为目标的 56%**。
要再往下走，可动的只剩「每组第一行罗盘」（20 个组恒定 ×5 = 100 个）：
例如第一行 5→3 可再 -40 ⇒ 143 ≈ 目标。
用户本次明确的只是「第二档 5→2」⇒ **第一行不动**，差额留给下一次拍板。
"""
import io
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
REPO = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniversary-20260824")


def T(n):
    return os.path.join(REPO, "tsv", n)


COMPASS = "1057"
OLD, NEW = "5", "2"
BP_GROUPS = ("163", "164")
SUPER_COL = 6                      # c6 SuperReward
QTY_COL = 5                        # Reward 表的数量列
ITEM_COL = 3


def read(p):
    with io.open(p, "r", encoding="utf-8", newline="") as f:
        return f.read().split("\n")


def write(p, lines):
    tmp = p + ".tmp"
    with io.open(tmp, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))
    os.replace(tmp, p)             # 原子写


# ---------- 1. 定位：至尊档第 2 格是罗盘的那些 Reward 行 ----------
bp = read(T("ActvBattlePassScore__BattlePassScoreReward.tsv"))
rwl = read(T("Reward__Reward.tsv"))

groups = {}                        # 奖励组 -> [Reward行下标]
for i, l in enumerate(rwl):
    f = l.split("\t")
    if len(f) > QTY_COL and f[1].isdigit():
        groups.setdefault(f[1], []).append(i)

# 全表引用计数，用于「独占」断言
refs = {}
for l in bp[6:]:
    f = l.split("\t")
    for c in (4, 5, 6):
        if len(f) > c and f[c].strip():
            refs[f[c]] = refs.get(f[c], 0) + 1

targets = []                       # (bp组, 等级, 奖励组, 要改的Reward行下标)
for l in bp[6:]:
    f = l.split("\t")
    if len(f) <= SUPER_COL or f[1] not in BP_GROUPS:
        continue
    grp = f[SUPER_COL]
    idxs = groups.get(grp, [])
    # 组内所有「罗盘」行
    comp = [i for i in idxs if rwl[i].split("\t")[ITEM_COL] == COMPASS]
    if len(comp) < 2:
        continue                   # 罗盘+钻石 的那 6 个组，只有 1 行罗盘 ⇒ 不动
    assert len(comp) == 2, "组%s 有 %d 行罗盘（预期 2），结构变了需人工看" % (grp, len(comp))
    assert refs.get(grp) == 1, "奖励组 %s 被引用 %d 次（非独占），必须整组重建" % (grp, refs.get(grp))
    first, second = rwl[comp[0]].split("\t"), rwl[comp[1]].split("\t")
    assert first[QTY_COL] == OLD and second[QTY_COL] == OLD, \
        "组%s 两行罗盘不是 %s/%s，实为 %r/%r" % (grp, OLD, OLD, first[QTY_COL], second[QTY_COL])
    targets.append((f[1], f[2], grp, comp[1]))   # ★ 只改第二行

assert len(targets) == 28, "定位到 %d 处，预期 28 处（两期各 14）" % len(targets)

# ---------- 2. 就地改数量 ----------
for _g, _lv, _grp, i in targets:
    f = rwl[i].split("\t")
    f[QTY_COL] = NEW
    rwl[i] = "\t".join(f)
write(T("Reward__Reward.tsv"), rwl)


# ---------- 3. 反查：重读磁盘统计总量 ----------
def totals():
    rw2 = read(T("Reward__Reward.tsv"))
    g2 = {}
    for l in rw2:
        f = l.split("\t")
        if len(f) > QTY_COL and f[1].isdigit():
            g2.setdefault(f[1], []).append(f)
    out = {}
    for grp in BP_GROUPS:
        t = {}
        for l in bp[6:]:
            f = l.split("\t")
            if len(f) <= SUPER_COL or f[1] != grp:
                continue
            for c, tag in ((4, "免费"), (5, "进阶"), (6, "至尊")):
                for r in g2.get(f[c], []):
                    if r[ITEM_COL] == COMPASS:
                        t[tag] = t.get(tag, 0) + int(r[QTY_COL])
        out[grp] = t
    return out


after = totals()
# 至尊 = 14组×(5+2) + 6组×5 = 98 + 30 = 128
EXPECT_SUPER = 14 * (5 + 2) + 6 * 5
for grp in BP_GROUPS:
    t = after[grp]
    assert t.get("至尊") == EXPECT_SUPER, "组%s 至尊档罗盘 %s，预期 %d" % (grp, t.get("至尊"), EXPECT_SUPER)
    assert t.get("免费") == 20 and t.get("进阶") == 35, "组%s 免费/进阶被误伤：%s" % (grp, t)
# 第一行必须还是 5（没被连带改掉）
rw3 = read(T("Reward__Reward.tsv"))
g3 = {}
for l in rw3:
    f = l.split("\t")
    if len(f) > QTY_COL and f[1].isdigit():
        g3.setdefault(f[1], []).append(f)
for _g, _lv, grp, _i in targets:
    comp = [r for r in g3[grp] if r[ITEM_COL] == COMPASS]
    assert comp[0][QTY_COL] == OLD, "组%s 第一行罗盘被误改成 %s" % (grp, comp[0][QTY_COL])
    assert comp[1][QTY_COL] == NEW, "组%s 第二行罗盘没改到" % grp

print("== 批次28（巡航通行证至尊档砍罗盘）完成 ==")
print("  + 至尊档第2格 罗盘 %s → %s，共 %d 处（两期各 14）" % (OLD, NEW, len(targets)))
print()
print("  反查(读盘) 航海罗盘总量：")
print("     %-6s %-8s %-8s %-8s %s" % ("BP组", "免费", "进阶$9.99", "至尊$19.99", "合计"))
for grp, tag in (("163", "W1-W2 凌霜"), ("164", "W3-W4 柳柳")):
    t = after[grp]
    print("     %-6s %-8d %-8d %-8d %-6d  (%s)"
          % (grp, t["免费"], t["进阶"], t["至尊"], sum(t.values()), tag))
BEFORE = 225
now = sum(after["163"].values())
print("     改前：20 / 35 / 170 = %d   ⇒   改后：20 / 35 / %d = %d  (-%d, -%.1f%%)"
      % (BEFORE, after["163"]["至尊"], now, BEFORE - now, (BEFORE - now) / BEFORE * 100))
target = round(BEFORE * 2 / 3)
print("""
⏸ 距「砍 1/3」(目标 %d→%d) 还差 %d 个：可动的只剩「每组第一行罗盘」(20 组恒定 ×5 = 100 个)，
   例如第一行 5→3 可再 -40 ⇒ %d ≈ 目标。本次用户只明确了「第二档 5→2」，第一行未动，等拍板。"""
      % (BEFORE, target, now - target, now - 40))
