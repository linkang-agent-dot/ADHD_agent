# -*- coding: utf-8 -*-
r"""周年庆 块A 批次32：周年珍宝集市两处调整

## 用户 2026-08-26
1.「头像框道具应该替换本来那个解锁道具，到集市那个活动里面」
   + 截图指认那个圆形金环 + 「圆形金环 这个目前不是头像框，是解锁道具」
   + 「可以复用那个道具」
2.「集市的纪念卡不要放，删掉」

## 一、头像框去重：1080 → 至尊主题头像框
改前 1346/1347 各有**两个头像框 SKU、同价同限购**，就是重复卖：
| 行 | 道具 | 价 | 限购 | 排序 |
|---|---|---|---|---|
| 134602 | **1080 头像框自选礼包**（全局通用件，19 个活动共用） | 勋章1000 | 1 | 998 |
| 134614 | 5304312 鎏金纪年·主题头像框（后加的） | 勋章1000 | 1 | 995 |

做法 = **把 134602 的道具换成至尊框，删掉后加的 134614**。
这样保住原 SKU 的价位/限购/排序（998 在列表更靠前），且不动 `1080` 本身
（它是 type=20 自选宝箱、19 个活动在用的全局件，删它会波及别处）。
1347 侧同理：134702 换成 5301412，删 134714。

## 二、集市不再卖纪念卡
删 `134603`（月下定心 180090）/ `134703`（周年私誓 180087）两行。
⚠️ 这会让纪念卡总量从 62 掉到 61（原账：礼包39 + 累计20 + 拼图1 + **集市2** = 62）。
用户明确要求删，**差额留给用户拍板**（本批不自行往别的渠道补，避免偷偷改投放）。

## 三、顺带（本批一并落）：至尊头像框道具的图标改成框本体图
现役惯例：头像框道具的 `c20` 图标**用框本体图**（80103 用 `AvatarFrame_anniversary`、
世界杯那 30 多张各用自己的框），而至尊件当时挂的是 `img_hero_supremeset_icon_frame`
（套装组件通用金环）—— 这就是用户截图里看到的那个金环。
⇒ 改成各自的 `Img_Player_AvatarFrame_anniv_*_supreme`。
头衔那两件保持通用图标 `icon_global_anniversarytitle`（头衔的惯例就是通用图标，见 82012）。
（该项若已在上一步单独改过，本批断言会识别并跳过。）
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


ITEM_COL = 3
GENERIC_FRAME_PACK = "1080"
# 原 SKU 行 -> 换成的至尊框道具
SWAP = {"134602": "5304312", "134702": "5301412"}
# 后加的重复行（删）
DROP_DUP = {"134614": "5304312", "134714": "5301412"}
# 纪念卡 SKU（删）
DROP_CARD = {"134603": "180090", "134703": "180087"}
report = []

p = T("ActvExchange__ActvExchange.tsv")
lines = read(p)
rows = {l.split("\t")[0]: l.split("\t") for l in lines if l.split("\t")[0].isdigit()}

# 前置校验：每一行都得是预期的内容，错了就停
for rid, want in SWAP.items():
    assert rid in rows, "缺行 " + rid
    assert rows[rid][ITEM_COL] == GENERIC_FRAME_PACK, \
        "行%s 的道具不是通用礼包 %s，实为 %r" % (rid, GENERIC_FRAME_PACK, rows[rid][ITEM_COL])
for rid, want in DROP_DUP.items():
    assert rid in rows, "缺行 " + rid
    assert rows[rid][ITEM_COL] == want, "行%s 不是 %s，实为 %r" % (rid, want, rows[rid][ITEM_COL])
for rid, want in DROP_CARD.items():
    assert rid in rows, "缺行 " + rid
    assert rows[rid][ITEM_COL] == want, "行%s 不是 %s，实为 %r" % (rid, want, rows[rid][ITEM_COL])

# 1) 换道具
kept_meta = {}
out = []
for l in lines:
    f = l.split("\t")
    rid = f[0] if f else ""
    if rid in SWAP:
        old = f[ITEM_COL]
        f[ITEM_COL] = SWAP[rid]
        kept_meta[rid] = (old, f[ITEM_COL], f[7], f[8], f[9] if len(f) > 9 else "")
        out.append("\t".join(f))
    elif rid in DROP_DUP or rid in DROP_CARD:
        continue                                   # 删
    else:
        out.append(l)
write(p, out)
report.append("集市头像框去重：%s 的道具 %s → 至尊框；删掉重复行 %s"
              % ("/".join(sorted(SWAP)), GENERIC_FRAME_PACK, "/".join(sorted(DROP_DUP))))
report.append("集市纪念卡下架：删 %s" % "/".join("%s(%s)" % (k, v) for k, v in sorted(DROP_CARD.items())))

# 2) 图标（若还没改）
p2 = T("Item__Item.tsv")
il = read(p2)
ICON = 20
ICON_NEW = {"5304312": "DK_Img_Player_AvatarFrame_anniv_frost_supreme",
            "5301412": "DK_Img_Player_AvatarFrame_anniv_liuliu_supreme"}
changed = []
for i, l in enumerate(il):
    f = l.split("\t")
    if f and f[0] in ICON_NEW and len(f) > ICON:
        if f[ICON] == ICON_NEW[f[0]]:
            continue                               # 已改过
        assert f[ICON] == "DK_img_hero_supremeset_icon_frame", \
            "道具%s 图标既不是通用金环也不是框本体图，实为 %r" % (f[0], f[ICON])
        f[ICON] = ICON_NEW[f[0]]
        il[i] = "\t".join(f)
        changed.append(f[0])
if changed:
    write(p2, il)
    report.append("头像框道具图标改框本体图：%s" % "/".join(sorted(changed)))
else:
    report.append("头像框道具图标已是框本体图，跳过")

# ---------- 反查 ----------
after = {l.split("\t")[0]: l.split("\t") for l in read(p) if l.split("\t")[0].isdigit()}
it = {l.split("\t")[0]: l.split("\t") for l in read(p2) if l.split("\t")[0].isdigit()}
for rid, want in SWAP.items():
    assert after[rid][ITEM_COL] == want
for rid in list(DROP_DUP) + list(DROP_CARD):
    assert rid not in after, "行%s 没删掉" % rid
# 1080 本身不能动
assert it[GENERIC_FRAME_PACK][4] == "20", "误改了通用礼包 1080 的 type"
still = sum(1 for f in after.values() if len(f) > ITEM_COL and f[1] in ("1346", "1347")
            and f[ITEM_COL] in ("180090", "180087"))
assert still == 0, "集市里还有纪念卡 %d 处" % still

print("== 批次32（集市头像框去重 + 纪念卡下架）完成 ==")
for x in report:
    print("  +", x)
print()
print("  反查(读盘) 1346/1347 的头像框 SKU：")
for rid in sorted(SWAP):
    f = after[rid]
    nm = it[f[ITEM_COL]][1]
    print("     行%-8s 活动%-6s 道具%-9s %-22s 勋章×%-6s 限%-3s 排序%s"
          % (rid, f[1], f[ITEM_COL], nm[:22], f[7], f[8], f[9] if len(f) > 9 else ""))
print("  集市纪念卡：%s" % ("✅ 已清零" if still == 0 else "🔴 还有"))
print("  通用礼包 1080：type=%s（未动，19 个活动共用）" % it[GENERIC_FRAME_PACK][4])
print("""
⚠️ 纪念卡总量因此从 62 掉到 61（原账：礼包39 + 累计20 + 拼图1 + 集市2 = 62 = 满级需求）。
   用户明确要求删集市那一档，差额**未自行往别处补** —— 要不要补、补到哪个渠道，等拍板。""")
