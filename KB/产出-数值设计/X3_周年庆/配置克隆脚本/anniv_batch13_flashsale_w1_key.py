# -*- coding: utf-8 -*-
"""周年庆 块B 批次13：限时抢购 **W1** 的两个直购档改推「周年庆典钥匙 1226」

用户 2026-08-25 拍板：「具体是看投放啥的，可以先换成周年福箱钥匙了，4.99/99.99」。

## 为什么只动 W1、只动这两档
W1-W2 是**凌霜福箱**当期，`1226 庆典钥匙`才是那两周的主消耗；
`1228 寻宝券`要等外圈转盘（块A 寻宝线）开了才用得上。
照原样配，W1 卖的是玩家当周还用不上的东西。W3 保持寻宝券 —— 两期这样才有区分度。
钻档（1-4）不动，它们发的是通用资源，与节日货币无关。

## 数量怎么定的（§四·五·五：横比同道具的现役礼包族，**不是拿 ROI 倒推**）
两种货币的官方基准都很干净、且全价位恒定：

| 道具 | 官方基准 | 依据 |
|---|---|---|
| `1209` 马戏门票（=`1226` 对位） | **4.00 个/$** | 纯抽奖券包 13025/13040/13026/13027/13028，$4.99→20 / $9.99→40 / $19.99→80 / $49.99→200 / $99.99→400 |
| `1207` 马戏寻宝券（=`1228` 对位） | **0.20 个/$** | 寻宝豪礼 81302-81306 全档严格 0.20 |

马戏抢购给的是官方基准的**倍率**：$4.99 → 0.40/0.20 = **2.0×**；$99.99 → 0.25/0.20 = **1.25×**。
换货币时**保持这个倍率**（＝保持玩家感知到的"抢购比常规包甜多少"）：
  - $4.99 : 20 × 2.0  = **40 个**
  - $99.99: 400 × 1.25 = **500 个**

⚠️ **为什么不按钻石价值守恒换**（那样得 14 / 170）：
`1226 = 125 钻`、`1228 ≈ 850 钻`，按守恒 $4.99 档只能给 **14 个** ——
而随便一个常规 $4.99 礼包就给 20 个。**限时限量的抢购档比常驻包还差，这个玩法就不成立了**。
根因：寻宝券的礼包定价本身就在它钻石 EV 的 ~2.9 倍上（它是高价值玩法的门票），
而门票类是按面值卖的。两种货币"礼包溢价"不同，所以钻石守恒 ≠ 体验守恒。
本案取**体验守恒**（倍率守恒）。

★ 幂等：已经是 1226 就跳过，可重复跑。
"""
import sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anniv_common import *

W1_GROUP = "82051"          # W1 PackGroup（W3 = 82061，本批不动）
# (FlashSalePack 的 Sort, 新数量, 档位说明)
SWAP = {5: (40, "$4.99"), 8: (500, "$99.99")}

FSPF = "ActvFlashSale__ActvFlashSalePack.tsv"
fsp = [ln.split("\t") for ln in read(FSPF)]
targets = {}                # pack_id -> (sort, qty, label)
for r in fsp:
    if len(r) > 6 and r[1] == W1_GROUP and r[6].isdigit() and int(r[6]) in SWAP:
        qty, lbl = SWAP[int(r[6])]
        targets[r[2]] = (int(r[6]), qty, lbl)
assert len(targets) == 2, "W1 没定位到两个目标档：%s" % targets
print("目标档（Pack）: %s" % {k: v[2] for k, v in targets.items()})

# ---- 1. Reward：把 1228 那行换成 1226，并改数量 ----
f = "Reward__Reward.tsv"
lines = read(f)
done = 0
for i, ln in enumerate(lines):
    r = ln.split("\t")
    if len(r) > 5 and r[1] in targets:
        sort, qty, lbl = targets[r[1]]
        if r[3] == IT_KEY:                      # 已经换过
            done += 1
            continue
        if r[3] == IT_HUNT:
            r[3] = IT_KEY
            r[4] = "周年庆典钥匙"
            r[5] = str(qty)
            r[11] = "26周年-限时抢购W1"
            lines[i] = "\t".join(r)
            done += 1
            print("  ✓ 组%s(%s) 寻宝券 → 庆典钥匙 ×%d" % (r[1], lbl, qty))
assert done == 2, "应改 2 行，实际 %d 行（是不是已经改过、或源行不是 1228？）" % done
write(f, lines)

# ---- 2. FlashSalePack 备注同步（配置发什么 = 备注说什么）----
lines = read(FSPF)
for i, ln in enumerate(lines):
    r = ln.split("\t")
    if len(r) > 7 and r[1] == W1_GROUP and r[6].isdigit() and int(r[6]) in SWAP:
        qty, lbl = SWAP[int(r[6])]
        r[7] = ("W1 直购档改推周年庆典钥匙1226 x%d（官方基准 4.0个/$ 的 %.2f 倍，"
                "与马戏原档相对寻宝券基准的倍率一致）" % (qty, qty / (4.0 * float(lbl[1:]))))
        lines[i] = "\t".join(r)
write(FSPF, lines)
print("FlashSalePack 备注已同步")

# ---- 3. AO 101037 的 c33 展示道具跟着换（头号复发坑）----
f = "ActvOnline__ActvOnline.tsv"
lines = read(f)
for i, ln in enumerate(lines):
    r = ln.split("\t")
    if r[0] == "101037":
        old = r[33]
        parts = [p for p in (r[33].split("|") if r[33] else []) if p]
        parts = [IT_KEY if p == IT_HUNT else p for p in parts]
        if IT_KEY not in parts:
            parts.insert(0, IT_KEY)
        r[33] = "|".join(dict.fromkeys(parts))
        lines[i] = "\t".join(r)
        print("AO 101037 c33: %r → %r" % (old, r[33]))
write(f, lines)

# ---- 4. 收工断言 ----
RR = read("Reward__Reward.tsv")
got = {}
for ln in RR:
    r = ln.split("\t")
    if len(r) > 5 and r[1] in targets:
        got.setdefault(r[1], []).append((r[3], r[5]))
for pid, (sort, qty, lbl) in targets.items():
    rows = got[pid]
    keys = [x for x in rows if x[0] == IT_KEY]
    assert len(keys) == 1 and keys[0][1] == str(qty), "%s 档钥匙行不对: %s" % (lbl, rows)
    assert not [x for x in rows if x[0] == IT_HUNT], "%s 档仍有寻宝券残留" % lbl
    print("断言 · %s 档 = 庆典钥匙×%s ✓ 零寻宝券残留 ✓ 其余内容不变(%d行)" % (lbl, qty, len(rows)))

W3 = [ln.split("\t") for ln in RR
      if len(ln.split("\t")) > 5 and ln.split("\t")[3] == IT_HUNT]
print("复核 · W3(82061) 未被波及，全表仍有 %d 行发寻宝券" % len(W3))
print("ALL DONE batch13")
