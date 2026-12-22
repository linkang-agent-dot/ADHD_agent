# -*- coding: utf-8 -*-
r"""周年庆 块A 批次30：至尊套装的头衔/头像框改成「头衔·头像框的正规配法」

## 用户 2026-08-26
「周年头衔和头像框解锁至尊皮肤那两个道具的 type 应该改成之前头衔和头像框的 type」
「头像框和头衔不是一个东西，别搞错了」（⇒ 两类分开核，别混着看）
「都按头衔和头像框的配法先配吧」
属性口径：「照现役同款」；头衔命名：「跟皮肤名称一样+头衔」

## 改前实况
至尊套装每套三件（`周年庆-至尊套装组件`）：
| 道具 | type | c7 | c8 |
|---|---|---|---|
| 5304311 / 5301411 高级皮肤 | 21 | 空 | 空 |
| **5304312 / 5301412 主题头像框** | **21** | 空 | 空 |
| **5304313 / 5301413 头衔凭证** | **21** | 空 | 空 |

`type=21` = `ITEM_TYPE_HERO_SKIN`（`StorageConst.cs:49`）。代码里有真实分支：
`UIBubbleTip.cs:273` 会拿 `UseParameter[0]` 当皮肤 ID 调 `ShowHeroSkinPreview`；
而这三件 UseParameter 也是空的 ⇒ 现在只是**展示凭证**，点了没有任何行为。

现役标准（两类分别核过，都是 type=9 `ITEM_TYPE_ITEM`）：
- 头衔类 10 个：8 个是 9（含周年六冠 82012-82017），2 个 21 就是这俩至尊件
- 头像框类 68 个：63 个是 9（含 80103 1周年彩环），3 个 20 是**自选宝箱**（不同东西，不动），2 个 21 是至尊件

## 关键：光改 type 不够，会变成"用了没反应"
现役件靠 **c7（使用类型）+ c8（目标ID|-1）** 才生效：
- 头衔 82012：`c7=18` / `c8=108|-1` → PlayerTitle 108「星辉·璀璨冠」
- 头像框 80103：`c7=4` / `c8=10017|-1` → AvatarFrameCfg 10017
至尊四件这两列**全空** ⇒ 必须同时补，且**目标 PlayerTitle / AvatarFrameCfg 得先存在**。
实查：PlayerTitle 只有 108-113 六冠（榜奖用），**没有至尊那套**；AvatarFrameCfg 也没有。⇒ 本批新建。

## 本批做什么（头衔线，4 项齐活）
1. 新建 `PlayerTitle 114/115`：照模板 108 逐列抄
   - c1 名字 = **纯皮肤名**：`鎏金纪年` / `盛宴礼服`
     用户定"跟皮肤名称一样+头衔"，而 PlayerTitle 的名字字段本身**不带**「头衔」二字 ——
     对照：道具 82012 叫「星辉·璀璨冠（头衔）」，而 `PlayerTitle_Name_108` 只叫「星辉·璀璨冠」。
     ⇒ "＋头衔"是道具名那一侧的写法，头衔本身就用皮肤名。
   - c2 框图 DK = 复用该套至尊已出的专用标题框（`anniv_title_*_radiant` 那套里凌霜/柳柳各自的）
   - c4 属性 = `100|1000`（照现役六冠同款，用户定"照现役同款"）
   - c5 获取来源、c6 图标、c7=3、c8 排序 照模板
2. `Item 5304313 / 5301413`：type 21→9，补 `c7=18`、`c8=114|-1` / `115|-1`
3. i18n：`TXT_PlayerTitle_Name_114/115` 十六语

## ⏸ 头像框线本批不做（缺美术，不是配置问题）
至尊主题头像框**没有框体美术**：仓里只有 `img_hero_supremeset_icon_frame`（套装界面的小图标
256×256），不是玩家头像框本体；`Img_Player_AvatarFrame_*` 这一族里没有 frost/liuliu/supreme 任何一张。
硬配会指向不存在的 DK ⇒ 解析成空 ⇒ 沿用上一张贴图（串成别人的框）。
⇒ `5304312 / 5301412` 与 `AvatarFrameCfg` 留到美术出图后一起做，本批不碰。
"""
import io
import os
import re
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


def tail_split(lines):
    return (lines[:-1], [""]) if lines and lines[-1] == "" else (lines, [])


TPL_TITLE = "108"                      # 星辉·璀璨冠
# (新头衔ID, 名字, 框图DK, 排序c8, 对应道具ID, 该套至尊皮肤ID)
NEW_TITLES = [
    ("114", "鎏金纪年", "DK_img_Activity_anniv_title_frost_radiant", "8", "5304313", "104302"),
    ("115", "盛宴礼服", "DK_img_Activity_anniv_title_liuliu_radiant", "9", "5301413", "101402"),
]
ITEM_TYPE_OLD, ITEM_TYPE_NEW = "21", "9"
USE_TYPE_TITLE = "18"                  # 照 82012 的 c7
report = []

# ---------- 1. PlayerTitle 新建 ----------
p = T("PlayerTitle__PlayerTitle.tsv")
lines = read(p)
lines, tail = tail_split(lines)
rows = {l.split("\t")[0]: l.split("\t") for l in lines if l.split("\t")[0].isdigit()}
tpl = rows.get(TPL_TITLE)
assert tpl is not None, "找不到模板头衔 " + TPL_TITLE
assert tpl[4] == "100|1000", "模板 108 的属性不是 100|1000，实为 %r" % tpl[4]
for tid, name, dk, order, _item, _skin in NEW_TITLES:
    assert tid not in rows, "PlayerTitle %s 已存在" % tid
for tid, name, dk, order, _item, _skin in NEW_TITLES:
    f = list(tpl)
    f[0] = tid
    f[1] = name
    f[2] = dk
    f[8] = order                       # c4 属性 / c5 来源 / c6 图标 / c7 品质 全照模板
    lines.append("\t".join(f))
write(p, lines + tail)
report.append("PlayerTitle 新建 %s（照模板 %s，属性沿用 %s）"
              % ("/".join(t[0] for t in NEW_TITLES), TPL_TITLE, tpl[4]))

# ---------- 2. Item：type 21→9 + 补 c7/c8 ----------
p = T("Item__Item.tsv")
lines = read(p)
title_of = {it: tid for tid, _n, _d, _o, it, _s in NEW_TITLES}
hit = []
for i, l in enumerate(lines):
    f = l.split("\t")
    if f and f[0] in title_of and len(f) > 8:
        assert f[4] == ITEM_TYPE_OLD, "道具%s 的 type 不是 %s，实为 %r" % (f[0], ITEM_TYPE_OLD, f[4])
        assert not f[7].strip() and not f[8].strip(), "道具%s 的 c7/c8 本来就有值：%r/%r" % (f[0], f[7], f[8])
        f[4] = ITEM_TYPE_NEW
        f[7] = USE_TYPE_TITLE
        f[8] = "%s|-1" % title_of[f[0]]
        lines[i] = "\t".join(f)
        hit.append(f[0])
assert set(hit) == set(title_of), "只改到 %s" % sorted(hit)
write(p, lines)
report.append("Item %s：type %s→%s，补 c7=%s / c8=<头衔ID>|-1"
              % ("/".join(sorted(hit)), ITEM_TYPE_OLD, ITEM_TYPE_NEW, USE_TYPE_TITLE))

# ---------- 3. i18n：头衔名十六语（从皮肤名结构剥离，零新翻译） ----------
p = T("i18n/Text__Text.tsv")
lines = read(p)
L0, LN = 3, 16
idx = {}
for i, l in enumerate(lines):
    for k in l.split("\t")[0].split("|"):
        k = k.strip()
        if k and k not in idx:
            idx[k] = i
langs = lines[0].split("\t")[L0:L0 + LN]
added = []
for tid, name, _d, _o, item, skin in NEW_TITLES:
    key = "TXT_PlayerTitle_Name_%s" % tid
    assert key not in idx, "%s 已存在" % key
    # ★ 从**皮肤名**结构剥离，不从道具名剥「凭证」。
    #   踩过一次：各语言「凭证」的说法差异极大 —— Token / Ficha de Título / Jeton de titre /
    #   Token Gelar / Titel-Marke / 증표 / 称号証 / Жетон титула / Gettone Titolo /
    #   Żeton Tytułu / Unvan Jetonu / เครื่องยืนยันฉายา。字面后缀表永远列不全，
    #   英文剥出「Gilded Chronicle - Title Token」就是这么来的。
    #   皮肤名的结构反而是统一的，且**皮肤名恒在第一段**：
    #     「鎏金纪年·凌霜」/「Gilded Chronicle - Frost」        → 2 段
    #     「盛宴礼服·柳柳·至尊」/「Feast Gown - Willow (Supreme)」→ 3 段（至尊皮多一段）
    #   🪤 一开始写成"去掉最后一段、其余拼回"，柳柳那张三段的就剥成了「盛宴礼服 - 柳柳」。
    #   ⇒ 一律**只取第一段**。
    src_key = "TXT_HeroSkin_Name_%s" % skin       # 例「鎏金纪年·凌霜」/「Gilded Chronicle - Frost」
    assert src_key in idx, "缺 " + src_key
    src = lines[idx[src_key]].split("\t")
    tmpl_row = lines[idx["TXT_PlayerTitle_Name_%s" % TPL_TITLE]].split("\t")
    row = list(tmpl_row)
    row[0] = key
    for j in range(LN):
        v = src[L0 + j].strip()
        assert v, "%s 第 %s 语为空" % (src_key, langs[j])
        parts = re.split(r"\s*[-–—·・]\s*", v)
        assert len(parts) >= 2, "%s 第 %s 语没有分隔符，剥不出皮肤名：%r" % (src_key, langs[j], v)
        first = parts[0].strip()
        assert first, "%s 第 %s 语第一段为空：%r" % (src_key, langs[j], v)
        row[L0 + j] = first
    lines.insert(idx["TXT_PlayerTitle_Name_%s" % TPL_TITLE] + 1, "\t".join(row))
    # 插入后下标全变，重建
    idx = {}
    for i, l in enumerate(lines):
        for k in l.split("\t")[0].split("|"):
            k = k.strip()
            if k and k not in idx:
                idx[k] = i
    added.append(key)
write(p, lines)
report.append("i18n 新建 %s（十六语由**皮肤名**去掉「- 角色名」后缀派生，零新翻译）"
              % "/".join(added))

# ---------- 反查 ----------
pt = {l.split("\t")[0]: l.split("\t") for l in read(T("PlayerTitle__PlayerTitle.tsv"))
      if l.split("\t")[0].isdigit()}
it = {l.split("\t")[0]: l.split("\t") for l in read(T("Item__Item.tsv"))
      if l.split("\t")[0].isdigit()}
i18 = {}
for l in read(T("i18n/Text__Text.tsv")):
    for k in l.split("\t")[0].split("|"):
        i18.setdefault(k.strip(), l.split("\t"))

print("== 批次30（至尊头衔改正规配法）完成 ==")
for x in report:
    print("  +", x)
print()
print("  反查(读盘)：")
for tid, name, dk, order, item, skin in NEW_TITLES:
    t = pt[tid]
    i = it[item]
    n = i18["TXT_PlayerTitle_Name_%s" % tid]
    assert i[4] == ITEM_TYPE_NEW and i[7] == USE_TYPE_TITLE and i[8] == "%s|-1" % tid
    assert t[4] == "100|1000"
    print("     头衔%-4s %-14s 属性=%-10s 框图=%s" % (tid, t[1][:14], t[4], t[2][:42]))
    print("        道具%-9s type=%-3s c7=%-3s c8=%-8s" % (item, i[4], i[7], i[8]))
    print("        i18n cn=%-14s en=%s" % (n[3], n[4]))
print("""
⏸ 头像框线本批未做（缺美术，不是配置问题）：
   至尊主题头像框没有框体本体图 —— 仓里只有 img_hero_supremeset_icon_frame（套装界面小图标），
   Img_Player_AvatarFrame_* 这一族里没有 frost/liuliu/supreme 任何一张。
   硬配会指向不存在的 DK ⇒ 解析成空 ⇒ 沿用上一张贴图（串成别人的框）。
   ⇒ 5304312 / 5301412 与对应 AvatarFrameCfg 等美术出图后一起做。""")
