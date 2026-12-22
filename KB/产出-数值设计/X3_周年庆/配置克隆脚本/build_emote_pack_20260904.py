# -*- coding: utf-8 -*-
"""26周年庆·表情阶梯礼包（ActvType63）+ 蛋糕表情进签到W3 —— 配置落地。

内容（用户 2026-09-04 拍板）：
  蛋糕表情不进礼包，改「下一批签到直接送」= 签到W3柳柳(ContentID 1409) 第7天 Reward 62904
  礼包 3 档 × $4.99（UITieredPack 硬编码只渲染 3 格）：
    档1 凌霜表情 + 周年庆典钥匙×20   ($5.00  ROI 100%)
    档2 柳柳表情 + 周年庆典钥匙×25   ($6.25  ROI 125%)
    档3 凌霜信物×2 + 柳柳信物×2 + 钥匙×5 ($9.25 ROI 185%)
  钥匙行价 = 4.00 个/$（锚点礼包 130063-67 全档一致）→ $0.25/个
  指定信物行价 = $2/个（KB reference_x3_roi_valuation §十五）
  表情本身不计入 ROI（外显惯例）
"""
from __future__ import annotations
import io, os, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

WT = r"C:/ADHD_agent/worktrees/gdconfig-anniv-emote-pack-20260904"


def load(rel):
    p = os.path.join(WT, rel)
    with io.open(p, encoding="utf-8", newline="") as f:
        raw = f.read()
    nl = "\r\n" if "\r\n" in raw else "\n"
    lines = raw.split(nl)
    trailing = lines[-1] == ""
    if trailing:
        lines = lines[:-1]
    return p, [l.split("\t") for l in lines], nl, trailing


def save(p, rows, nl, trailing):
    out = nl.join("\t".join(r) for r in rows) + (nl if trailing else "")
    tmp = p + ".tmp"
    with io.open(tmp, "w", encoding="utf-8", newline="") as f:
        f.write(out)
    os.replace(tmp, p)
    print("  written", os.path.relpath(p, WT))


def find(rows, key, col=0):
    for i, r in enumerate(rows):
        if len(r) > col and r[col] == key:
            return i
    raise KeyError(key)


def assert_free(rows, ids, col=0, label=""):
    have = {r[col] for r in rows[6:] if len(r) > col}
    clash = [i for i in ids if i in have]
    assert not clash, "ID 已被占用 %s: %s" % (label, clash)


# ---------------------------------------------------------------- Emoticons
p, rows, nl, tr = load("tsv/Emoticons__Emoticons.tsv")
assert_free(rows, ["260", "261", "262"], label="Emoticons")
ncol = max(len(r) for r in rows[:200])
new = [
    ["260", "DK_AnnivCake01", "", "[二周年快乐]", "周年庆", "1", "周年庆-签到W3柳柳第7天直接送(Item15477解锁)"],
    ["261", "DK_AnnivFrost01", "", "[干杯]", "凌霜", "1", "周年庆-表情阶梯礼包档1投放(Item15478解锁)"],
    ["262", "DK_AnnivLiuliu01", "", "[比心]", "柳柳", "1", "周年庆-表情阶梯礼包档2投放(Item15479解锁)"],
]
for r in new:
    while len(r) < ncol:
        r.append("")
# 插在 250 之后、300 之前，保持号段有序
at = find(rows, "250") + 1
rows[at:at] = new
save(p, rows, nl, tr)

# ---------------------------------------------------------------- Item
p, rows, nl, tr = load("tsv/Item__Item.tsv")
assert_free(rows, ["15477", "15478", "15479"], label="Item")
tpl = rows[find(rows, "15476")]
ITEMS = [
    ("15477", "二周年快乐（表情）", "使用后可获得聊天表情-二周年快乐。", "260",
     "DK_icon_global_AnnivCake01", "周年庆签到第7天获取", "聊天表情-周年庆签到"),
    ("15478", "干杯（表情）", "使用后可获得聊天表情-干杯。", "261",
     "DK_icon_global_AnnivFrost01", "周年庆「表情特惠」礼包获取", "聊天表情-周年庆表情阶梯礼包"),
    ("15479", "比心（表情）", "使用后可获得聊天表情-比心。", "262",
     "DK_icon_global_AnnivLiuliu01", "周年庆「表情特惠」礼包获取", "聊天表情-周年庆表情阶梯礼包"),
]
new = []
for iid, name, desc, param, dk, obtain, cat in ITEMS:
    r = list(tpl)
    r[0], r[1], r[2], r[3] = iid, name, cat, desc
    r[8] = param          # ItemType24 的 param = Emoticons.ID
    r[11] = obtain        # 获取途径文案
    r[20] = dk            # DK_Icon
    new.append(r)
at = find(rows, "15476") + 1
rows[at:at] = new
save(p, rows, nl, tr)

# ---------------------------------------------------------------- Reward
p, rows, nl, tr = load("tsv/Reward__Reward.tsv")
used_rowid = {r[0] for r in rows[6:] if r and r[0]}
used_group = {r[1] for r in rows[6:] if len(r) > 1 and r[1]}
assert not ({"81326", "81327", "81328"} & used_group), "Reward 组号被占"
ncol = max(len(r) for r in rows[:200])


def rrow(rowid, group, item, name, cnt):
    assert rowid not in used_rowid, "Reward 行 id 撞车 " + rowid
    used_rowid.add(rowid)
    r = [""] * ncol
    r[0], r[1], r[2], r[3], r[4], r[5] = rowid, group, "1", item, name, str(cnt)
    r[7], r[8] = "1", "10000"
    r[14] = rowid          # DisplayOrder 组内唯一 = 行 id
    return r


tier = [
    rrow("16105001", "81326", "15478", "干杯（表情）", 1),
    rrow("16105002", "81326", "1226", "周年庆典钥匙", 20),
    rrow("16105003", "81327", "15479", "比心（表情）", 1),
    rrow("16105004", "81327", "1226", "周年庆典钥匙", 25),
    rrow("16105005", "81328", "51043", "信物-凌霜", 2),
    rrow("16105006", "81328", "51014", "信物-柳柳", 2),
    rrow("16105007", "81328", "1226", "周年庆典钥匙", 5),
]
at = find(rows, "8132504") + 1          # 紧跟门票阶梯组，同族相邻
rows[at:at] = tier

# 蛋糕表情 → 签到W3 柳柳 第7天（组 62904）
# ☠ Reward 组内行 id 必须**严格连续**（reward_def.py: max != min+len-1 就 raise）。
# 62904 现有唯一行 16103505 → 追加行只能是 16103506，不能另开号段。
cake = rrow("16103506", "62904", "15477", "二周年快乐（表情）", 1)
at = find(rows, "16103505") + 1
rows[at:at] = [cake]
save(p, rows, nl, tr)

# ---------------------------------------------------------------- Pack
p, rows, nl, tr = load("tsv/Pack__Pack.tsv")
assert_free(rows, ["81326", "81327", "81328"], label="Pack")
tpl = rows[find(rows, "81325")]
PACKS = [
    ("81326", "周年表情特惠-档1-$4.99", "81326", "周年表情特惠", "凌霜专属聊天表情【干杯】+ 周年庆典钥匙，逐档解锁！"),
    ("81327", "周年表情特惠-档2-$4.99", "81327", "周年表情特惠", "柳柳专属聊天表情【比心】+ 周年庆典钥匙，逐档解锁！"),
    ("81328", "周年表情特惠-档3-$4.99", "81328", "周年表情特惠", "凌霜与柳柳的英雄信物 + 周年庆典钥匙，压轴大奖！"),
]
new = []
for pid, memo, rw, name, desc in PACKS:
    r = list(tpl)
    r[0] = pid
    r[2] = memo
    r[6] = "4.99"
    r[7] = "105"           # PackPrice $4.99
    r[13] = rw             # Content = Reward 组
    r[35] = name
    r[36] = desc
    r[40] = "202"          # UnionGiftCfg $3.99~7.99
    new.append(r)
at = find(rows, "81325") + 1
rows[at:at] = new
save(p, rows, nl, tr)

# ---------------------------------------------------------------- ChainPack
p, rows, nl, tr = load("tsv/Pack__ChainPack.tsv")
assert_free(rows, ["710"], label="ChainPack")
tpl = rows[find(rows, "709")]
r = list(tpl)
r[0] = "710"
r[1] = "周年表情特惠"
r[3] = "DK_img_Activity_anniv_gacha_icon"
r[4] = "81326|81327|81328"
r[6] = "6001"              # 礼包-永久，生命周期由活动 GiftInfo 控
r[7] = "4"                 # CustomParameters=4=TIERED
r[8] = ""                  # Video 空 → UITieredPack 自动隐藏 VideoRoot
if len(r) > 9:
    r[9] = "26周年庆-表情阶梯礼包(克隆709结构,3档$4.99买后解锁下一档;档1凌霜表情/档2柳柳表情/档3双信物)"
at = find(rows, "709") + 1
rows[at:at] = [r]
save(p, rows, nl, tr)

# ---------------------------------------------------------------- ActvOnline
p, rows, nl, tr = load("tsv/ActvOnline__ActvOnline.tsv")
assert_free(rows, ["103105"], label="ActvOnline")
tpl = rows[find(rows, "103104")]
r = list(tpl)
r[0] = "103105"
r[1] = "26周年庆-表情阶梯礼包"
r[2] = "周年表情特惠"
r[3] = "限时阶梯礼包，逐档解锁凌霜与柳柳专属聊天表情，末档送双英雄信物！"
r[4] = "710"               # ContentID = ChainPack id
r[31] = "710"
r[21] = "DK_img_Activity_anniv_gacha_icon"
at = find(rows, "103104") + 1
rows[at:at] = [r]

# 累充白名单：AO 100601 field[49] 追加 3 个新付费包
i = find(rows, "100601")
wl = rows[i][49].split("|") if rows[i][49] else []
add = [x for x in ("81326", "81327", "81328") if x not in wl]
rows[i][49] = "|".join(wl + add)
print("  累充白名单 100601 追加:", add, "→ 共", len(wl) + len(add), "个包")
save(p, rows, nl, tr)

print("\nDONE")
