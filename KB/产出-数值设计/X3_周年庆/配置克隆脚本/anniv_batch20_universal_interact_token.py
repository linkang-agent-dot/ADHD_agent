# -*- coding: utf-8 -*-
r"""周年庆 块A 批次20：通用互动信物 + 接入福箱排行榜（1名5个 / 2-3名3个 / 4-10名1个）

用户 2026-08-25：
  「还要出一个互动解锁道具，第一名5个第2-3名3个；4-10名1个」
  「信物可以做一个通用的就行，选一个吧」「然后元素通用点」

## 实查：机制早就有，而且通用件**纯配置可做**
`HeroClubInteract__HeroClubInteract.tsv` 的 **c22 耳语解锁道具 / c23 亲昵解锁道具**
按「英雄+皮肤」**逐行指定道具 ID**。道具本身不需要知道自己解锁哪个互动 ——
**是互动行指向道具，不是道具指向互动** ⇒ 同一个道具 ID 填进多行即成"通用"。

现状：全表 56 行里只有 3 行配了解锁道具
| 行 | 英雄 | 专属互动 | 耳语 / 亲昵 |
|---|---|---|---|
| 14 | 1014 柳柳（盛宴礼服） | 2 个 | 5301414 / 5301415 |
| 17 | 1017 赛米拉（永恒誓约） | 2 个 | 5301714 / 5301715 |
| 43 | 1043 凌霜（鎏金纪年） | 2 个 | 5304314 / 5304315 |
⇒ 全服一共 **6 个专属互动**。

## ★为什么敢直接替掉那 4 个专属信物
它们的 `c11 获取途径` 写的是 **「暂无获取渠道」** —— 压根没有任何渠道能拿到，
替成通用件**零损失**（不会剥夺玩家已有的获取路径）。

## 设计（用户授权「选一个吧」，我定）
新建 **Item 1230「万能互动信物」**，一个换任意一个专属互动。
- ID 落 **1230**：紧邻周年四货币 1226-1229，同族好找；不进 5304xxx（那是凌霜皮资产段，通用件不该住那）
- 行模板克隆 5304314（**c4 类型=21**，与现役解锁凭证同类型，行为一致）
- 六个互动全部指向它：行 14/17/43 的 c22 与 c23 都填 1230
⇒ 数量语义变得干净：**5 个 = 解锁 6 个互动里的 5 个**，正好卡在"给到顶但不给满"。

## 榜位（覆盖 4-10，注意与头衔的 4-20 不同）
| 名次 | slot 组（榜2010 / 2012 / 2014） | 给量 |
|---|---|---|
| 1 | 62211 / 62311 / 62801 | **5** |
| 2 | 62212 / 62312 / 62802 | **3** |
| 3 | 62213 / 62313 / 62803 | **3** |
| 4-5 | 62214 / 62314 / 62804 | **1** |
| 6-10 | 62215 / 62315 / 62805 | **1** |
| 11-20 | 62216 / 62316 / 62806 | **不给** |

## ⚠️ 两条来自上一批的教训，本批已规避
1. **行 id 组内必须连续**且 `c14 = 行id` ⇒ 加行只能**整组重建追加到末尾**，不能就地插。
2. 🔴 上批把「就地改」排在「整组重建」**之前**，重建又按旧模板覆盖回去，
   导致名次4-20 发错档头衔。⇒ **本批只做整组重建，不混就地改**，从源头避免顺序陷阱。
"""
import io
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
REPO = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniversary-20260824")
T = lambda n: os.path.join(REPO, "tsv", n)

TOKEN = "1230"
TOKEN_NAME = "万能互动信物"
TOKEN_DESC = "可解锁任意英雄的一个专属互动（耳语 / 亲昵）。使用后永久生效。"
TOKEN_GET = "周年福箱排行榜获取"
TOKEN_ICON = "DK_icon_global_anniv_interact_token"      # 待出图（元素通用：金+象牙白，不带皮肤专属符号）
SRC_ITEM = "5304314"
INTERACT_ROWS = ("14", "17", "43")

# 组 → 给量（0 = 不给）
GIVE = {}
for base in (62211, 62311, 62801):
    GIVE[str(base)] = 5
    GIVE[str(base + 1)] = 3
    GIVE[str(base + 2)] = 3
    GIVE[str(base + 3)] = 1
    GIVE[str(base + 4)] = 1
NEW_ROW_BASE = 16104500


def read(p):
    with io.open(p, "r", encoding="utf-8", newline="") as f:
        return f.read().split("\n")


def write(p, lines):
    tmp = p + ".tmp"
    with io.open(tmp, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))
    os.replace(tmp, p)


def tail_split(lines):
    return (lines[:-1], [""]) if lines and lines[-1] == "" else (lines, [])


report = []

# ---------- 1. Item 1230 万能互动信物 ----------
p = T("Item__Item.tsv")
lines = read(p)
lines, tail = tail_split(lines)
assert not any(l.split("\t")[0] == TOKEN for l in lines), "Item %s 已存在" % TOKEN
src = next(l for l in lines if l.split("\t")[0] == SRC_ITEM).split("\t")
assert src[4] == "21", "模板 %s 的类型不是 21，实为 %r" % (SRC_ITEM, src[4])
f = list(src)
f[0] = TOKEN
f[1] = TOKEN_NAME
f[2] = "道具-周年庆"
f[3] = TOKEN_DESC
f[11] = TOKEN_GET                      # 原「暂无获取渠道」
f[20] = TOKEN_ICON
lines.append("\t".join(f))
write(p, lines + tail)
report.append("Item %s「%s」已建（克隆 %s，类型 21 与现役解锁凭证同类）" % (TOKEN, TOKEN_NAME, SRC_ITEM))

# ---------- 2. HeroClubInteract：六个互动全部指向通用件 ----------
p = T("HeroClubInteract__HeroClubInteract.tsv")
lines = read(p)
swapped = []
for i, l in enumerate(lines):
    fl = l.split("\t")
    if fl and fl[0] in INTERACT_ROWS and len(fl) > 23:
        old = (fl[22], fl[23])
        assert old[0] not in ("", "0") and old[1] not in ("", "0"), "行%s 原本没配解锁道具" % fl[0]
        fl[22] = fl[23] = TOKEN
        lines[i] = "\t".join(fl)
        swapped.append("行%s(英雄%s) %s/%s → %s" % (fl[0], fl[1], old[0], old[1], TOKEN))
assert len(swapped) == 3, "只改到 %d 行" % len(swapped)
write(p, lines)
report.append("HeroClubInteract 三行六个互动全部指向 %s：%s" % (TOKEN, " ｜ ".join(swapped)))

# ---------- 3. Reward：15 个组整组重建（不混就地改，避开上批的顺序陷阱） ----------
p = T("Reward__Reward.tsv")
lines = read(p)
lines, tail = tail_split(lines)
by_group = {}
for ln in lines:
    fl = ln.split("\t")
    if len(fl) > 5 and fl[1].isdigit():
        by_group.setdefault(fl[1], []).append(fl)

targets = sorted(GIVE, key=int)
for g in targets:
    assert g in by_group, "缺组 " + g
    assert not any(r[3] == TOKEN for r in by_group[g]), "组 %s 已有 %s" % (g, TOKEN)

drop = {r[0] for g in targets for r in by_group[g]}
kept = [ln for ln in lines if ln.split("\t")[0] not in drop]

rid = NEW_ROW_BASE
appended = 0
for g in targets:
    rows = by_group[g]
    for r in rows:                                     # 原有奖励逐行搬（含头衔），只换号
        fl = list(r); fl[0] = str(rid); fl[14] = str(rid)
        kept.append("\t".join(fl)); rid += 1; appended += 1
    fl = list(rows[-1])                                # 以组内末行为模板补信物行
    fl[0] = str(rid); fl[14] = str(rid)
    fl[3] = TOKEN; fl[4] = ""; fl[5] = str(GIVE[g])
    kept.append("\t".join(fl)); rid += 1; appended += 1
write(p, kept + tail)
report.append("Reward 整组重建 %d 组 / %d 行（行 id %d 起连续）" % (len(targets), appended, NEW_ROW_BASE))

print("== 周年庆 批次20（通用互动信物）完成 ==")
for x in report:
    print("  +", x)
print("""
榜位：名次1 = 5 个 · 名次2/3 = 3 个 · 名次4-5 / 6-10 = 1 个 · 名次11-20 不给
（覆盖 4-10，**与头衔的 4-20 不同**，别按头衔那套套用）
三条榜同配：2010 凌霜池 / 2012 柳柳池 / 2014 外圈内圈

⚠️ 待出图：%s（124×136 或道具图标 256×256 —— 按 Item 图标口径 256×256）
   元素要**通用**：金 + 象牙白，别带凌霜黑曜/柳柳蓝晶这类皮肤专属符号
""" % TOKEN_ICON)
