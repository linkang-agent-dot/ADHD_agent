# -*- coding: utf-8 -*-
r"""周年庆 块A 批次18：头衔三档接入排行榜（嵌套发放，覆盖前 20）

用户 2026-08-25：
  「头衔弄排行榜里面，调一下数值，覆盖到前20」
  「之前只覆盖到前10 有点问题，然后**第一档有全部的头衔，第二档有除了第一的头衔，第三档就只有第三档头衔了**」

⇒ **嵌套式发放**（最高名次拿全套，才有"收集齐三个框"的稀缺感）：

| 名次 | slot 行 | 发的头衔 |
|---|---|---|
| 1 | `1` | 璀璨 + 黄金 + 白银（3 个） |
| 2-3 | `2` / `3` | 黄金 + 白银（2 个） |
| 4-20 | `4-5` / `6-10` / `11-20` | 白银（1 个） |

## 六个头衔（复用 108/109 当璀璨档，另建 4 个）
| 线 | 档 | PlayerTitle | Item | 框 DK（皇冠三档产物） |
|---|---|---|---|---|
| 凌霜 | 璀璨 | **108** 复用 | **82012** 复用 | `DK_img_Activity_anniv_title_frost_radiant` |
| 凌霜 | 黄金 | **110** | **82014** | `..._frost_gold` |
| 凌霜 | 白银 | **111** | **82015** | `..._frost_silver` |
| 柳柳 | 璀璨 | **109** 复用 | **82013** 复用 | `..._liuliu_radiant` |
| 柳柳 | 黄金 | **112** | **82016** | `..._liuliu_gold` |
| 柳柳 | 白银 | **113** | **82017** | `..._liuliu_silver` |

## ★ 为什么要"整组重建追加到末尾"而不是就地插行
`Reward__Reward.tsv` 的**行 id 组内必须连续**，且 `c14 DisplayOrder == 行 id`；
而各组在文件里是**连号紧邻排布**的（组 62211 = 16102229-16102233，组 62212 紧接 16102234…）。
⇒ 往组 62211 里插 2 行会**撞掉组 62212 的号**。
所以对需要加行的组：**删掉旧行 → 用全新连续号整组重建、追加到文件末尾**（其余组一行不动）。
只需换道具、不加行的组（名次 4-20）**就地改 c3/c4 即可**。

## 顺带修掉的马戏残留（三处，都会直接进玩家界面）
- `PlayerTitle 108.c2` 框 DK = `DK_circus_icon_title` ← 凌霜线的框从没换过，还指着马戏的
- `Item 82012/82013` 备注「玩家头衔-马戏节」、描述「**马戏**福箱排行榜顶端荣耀」
- `Item 82012.c20` 图标 DK = `DK_icon_global_circustitle`（马戏残留）

## 🟡 已知缺口（不阻塞，配置侧先接好）
头衔是**两张图两个规格**：框 752×192 + 道具图标 256×256。
框六张齐了（皇冠三档产物），**道具图标只有一张**（`DK_icon_global_anniversarytitle`），
六档暂时共用；六档专属图标待出。
"""
import io
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
REPO = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniversary-20260824")
T = lambda n: os.path.join(REPO, "tsv", n)

# (PlayerTitle, Item, 线, 档, 中文名, 框DK)
TIERS = [
    ("108", "82012", "frost",  "radiant", "星辉·璀璨冠", "DK_img_Activity_anniv_title_frost_radiant"),
    ("110", "82014", "frost",  "gold",    "星辉·黄金冠", "DK_img_Activity_anniv_title_frost_gold"),
    ("111", "82015", "frost",  "silver",  "星辉·白银冠", "DK_img_Activity_anniv_title_frost_silver"),
    ("109", "82013", "liuliu", "radiant", "盛宴·璀璨冠", "DK_img_Activity_anniv_title_liuliu_radiant"),
    ("112", "82016", "liuliu", "gold",    "盛宴·黄金冠", "DK_img_Activity_anniv_title_liuliu_gold"),
    ("113", "82017", "liuliu", "silver",  "盛宴·白银冠", "DK_img_Activity_anniv_title_liuliu_silver"),
]
ITEM_ICON = "DK_icon_global_anniversarytitle"   # 六档暂共用，专属图标待出
DESC = "使用后可获得传说级头衔。周年庆典排行榜的荣耀印记，%s档。"
GET = "周年福箱排行榜获取"

# 每条线：榜 → {slot组: [该组要发的头衔 item...]}
def tier_items(line):
    d = {t[3]: t[1] for t in TIERS if t[2] == line}
    return d["radiant"], d["gold"], d["silver"]

FR, FG, FS = tier_items("frost")
LR, LG, LS = tier_items("liuliu")
# 组 → 头衔列表（顺序即展示顺序）
PLAN = {}
for base, (r, g, s) in ((62211, (FR, FG, FS)), (62311, (LR, LG, LS)), (62801, (LR, LG, LS))):
    PLAN[str(base)]     = [r, g, s]   # 名次 1
    PLAN[str(base + 1)] = [g, s]      # 名次 2
    PLAN[str(base + 2)] = [g, s]      # 名次 3
    PLAN[str(base + 3)] = [s]         # 名次 4-5
    PLAN[str(base + 4)] = [s]         # 名次 6-10
    PLAN[str(base + 5)] = [s]         # 名次 11-20
OLD_TITLES = {"82012", "82013"}
NEW_ROW_BASE = 16104300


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

# ---------- 1. PlayerTitle：新建 4 个 + 修 108/109 的框 DK ----------
p = T("PlayerTitle__PlayerTitle.tsv")
lines = read(p)
lines, tail = tail_split(lines)
src_i = next(i for i, l in enumerate(lines) if l.split("\t")[0] == "108")
src = lines[src_i].split("\t")
exist = {l.split("\t")[0] for l in lines}
new = []
for pt, item, line, tier, cn, frame in TIERS:
    if pt in exist:
        i = next(i for i, l in enumerate(lines) if l.split("\t")[0] == pt)
        f = lines[i].split("\t")
        old = f[2]
        f[1], f[2], f[5], f[6] = cn, frame, GET, ITEM_ICON
        lines[i] = "\t".join(f)
        report.append("PlayerTitle %s 复用：名=%s 框DK %s → %s" % (pt, cn, old, frame))
    else:
        f = list(src)
        f[0], f[1], f[2], f[5], f[6] = pt, cn, frame, GET, ITEM_ICON
        new.append("\t".join(f))
lines.extend(new)
write(p, lines + tail)
report.append("PlayerTitle 新建 %d 个（110/111 凌霜黄金白银 · 112/113 柳柳黄金白银）" % len(new))

# ---------- 2. Item：新建 4 个头衔道具 + 修 82012/82013 残留 ----------
p = T("Item__Item.tsv")
lines = read(p)
lines, tail = tail_split(lines)
src_i = next(i for i, l in enumerate(lines) if l.split("\t")[0] == "82012")
src = lines[src_i].split("\t")
exist = {l.split("\t")[0] for l in lines}
new = []
TIERCN = {"radiant": "璀璨", "gold": "黄金", "silver": "白银"}
for pt, item, line, tier, cn, frame in TIERS:
    if item in exist:
        i = next(i for i, l in enumerate(lines) if l.split("\t")[0] == item)
        f = lines[i].split("\t")
        f[1] = cn + "（头衔）"
        f[2] = "道具-周年庆"                       # 原「玩家头衔-马戏节」
        f[3] = DESC % TIERCN[tier]                # 原描述带「马戏」
        f[8] = "%s|-1" % pt
        f[11] = GET
        f[20] = ITEM_ICON                         # 原 DK_icon_global_circustitle（马戏残留）
        lines[i] = "\t".join(f)
        report.append("Item %s 修残留：名=%s 备注/描述/图标DK 全去马戏" % (item, f[1]))
    else:
        f = list(src)
        f[0], f[1] = item, cn + "（头衔）"
        f[2] = "道具-周年庆"
        f[3] = DESC % TIERCN[tier]
        f[8] = "%s|-1" % pt
        f[11] = GET
        f[20] = ITEM_ICON
        new.append("\t".join(f))
lines.extend(new)
write(p, lines + tail)
report.append("Item 新建 %d 个头衔道具（82014-82017）" % len(new))

# ---------- 3. Reward：名次 1/2/3 三组整组重建；4-20 三组就地换道具 ----------
p = T("Reward__Reward.tsv")
lines = read(p)
lines, tail = tail_split(lines)
by_group = {}
for ln in lines:
    f = ln.split("\t")
    if len(f) > 5 and f[1].isdigit():
        by_group.setdefault(f[1], []).append(f)

rebuild = [g for g in PLAN if len(PLAN[g]) > 1]        # 名次 1/2/3 需要加行
inplace = [g for g in PLAN if len(PLAN[g]) == 1]       # 名次 4-20 只换道具

# 3a 就地换道具（含 62805/62806 原本没有头衔 → 归入 rebuild）
swapped, added_to_inplace = 0, []
for g in list(inplace):
    rows = by_group.get(g, [])
    hit = [r for r in rows if r[3] in OLD_TITLES]
    if hit:
        for r in hit:
            r[3] = PLAN[g][0]
            r[4] = ""                                  # 备注列不可信，清掉免留旧名
            swapped += 1
    else:
        added_to_inplace.append(g)                     # 该组本来没头衔，要加行 → 转 rebuild
        rebuild.append(g)
        inplace.remove(g)
report.append("Reward 就地换道具 %d 行（名次 4-20 改发白银）" % swapped)
if added_to_inplace:
    report.append("原本没头衔、转为整组重建的组: %s" % added_to_inplace)

# 3b 整组重建（删旧行 → 新连续号追加末尾）
drop = set()
for g in rebuild:
    for r in by_group.get(g, []):
        drop.add(r[0])
kept = [ln for ln in lines if ln.split("\t")[0] not in drop]

rid = NEW_ROW_BASE
appended = 0
for g in sorted(rebuild, key=int):
    rows = by_group.get(g, [])
    body = [r for r in rows if r[3] not in OLD_TITLES]          # 非头衔奖励原样保留
    for r in body:
        f = list(r); f[0] = str(rid); f[14] = str(rid)
        kept.append("\t".join(f)); rid += 1; appended += 1
    tpl = next((r for r in rows if r[3] in OLD_TITLES), None) or body[0]
    for it in PLAN[g]:                                          # 按档位顺序补齐头衔行
        f = list(tpl)
        f[0] = str(rid); f[14] = str(rid)
        f[3] = it; f[4] = ""; f[5] = "1"
        kept.append("\t".join(f)); rid += 1; appended += 1
write(p, kept + tail)
report.append("Reward 整组重建 %d 组 / %d 行（行 id %d 起连续，c14=行id）" % (len(rebuild), appended, NEW_ROW_BASE))

print("== 周年庆 批次18（头衔三档 · 嵌套发放 · 覆盖前20）完成 ==")
for x in report:
    print("  +", x)
print("""
嵌套结构：名次1 = 璀璨+黄金+白银 · 名次2-3 = 黄金+白银 · 名次4-20 = 白银
三条榜都按此配：2010(凌霜池) / 2012(柳柳池) / 2014(外圈内圈·W4 走柳柳线)

⚠️ 待办：
  1. 六个框 DK 要注册（皇冠三档产物已在 KB，工具 x3_dk_register.py --ns Activity）
  2. 头衔道具图标六档暂共用 DK_icon_global_anniversarytitle，专属图标待出
  3. 新头衔名/描述要进 i18n（PlayerTitle.c1 与 Item.c1/c3 都是 i18n 源文本）
""")
