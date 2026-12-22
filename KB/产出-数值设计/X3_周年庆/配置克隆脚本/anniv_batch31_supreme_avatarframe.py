# -*- coding: utf-8 -*-
r"""周年庆 块A 批次31：至尊套装「主题头像框」按正规头像框配法落地（批次30 的头像框线补齐）

## 上下文
批次30 已把**头衔线**做完（PlayerTitle 114/115 + Item 5304313/5301413 type 21→9 + c7/c8）。
头像框线当时**卡在缺美术**：`Img_Player_AvatarFrame_*` 那 99 张里没有 frost/liuliu/supreme。
本批：美术已出并注册（用户 2026-08-26「出个头像框美术吧」），把配置接上。

## 美术侧已完成（本批的前置）
- `Img_Player_AvatarFrame_anniv_frost_supreme` / `..._liuliu_supreme`，256×256 透明底
- 注册进 **Item** namespace（跟随周年/GVG/AFD 那批"活动奖励类"头像框的既有归属；
  `Personalise` namespace 里那 94 张是常规头像框。两者 objPath 都指向
  `Spirits/Personalise/AvatarFrame/`，只是注册位置不同）
- 中央镂空已按现役实测门线校验（≤900px 探入；实测 frost 20 / liuliu 344，
  现役最脏的 AFD 是 1628）

## 本批做什么
1. 新建 `PersonalizeAvatarFrameCfg 10094/10095`：照模板 10017（1周年彩环）逐列抄
   - c4 资源 DK = 各自新出的框
   - c8 属性值 = `20000`（照 10017 同款；用户定"照现役同款"）
   - c2 获取来源 / c3 / c6 / c7 照模板
2. `Item 5304312 / 5301412`：type 21→9，补 `c7=4`（头像框使用类型，照 80103）、`c8=<框ID>|-1`
3. i18n：`TXT_PersonalizeAvatarFrameCfg_SourceDesc_10094/10095`

## 命名口径沿用批次30
头像框名走**纯皮肤名**（`鎏金纪年` / `盛宴礼服`），十六语从 `TXT_HeroSkin_Name_*`
按分隔符**只取第一段**剥离 —— 别从道具名剥「凭证/主题头像框」，各语言说法差异极大
（Token / Ficha / Jeton / 증표 / 証 / Жетон / Gettone / Żeton / Jetonu / เครื่องยืนยัน）。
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


TPL_FRAME = "10017"                    # 1周年彩环
DK_COL, ATTR_COL = 4, 8
# (新框ID, 资源DK, 对应道具ID, 该套至尊皮肤ID)
NEW_FRAMES = [
    ("10094", "DK_Img_Player_AvatarFrame_anniv_frost_supreme", "5304312", "104302"),
    ("10095", "DK_Img_Player_AvatarFrame_anniv_liuliu_supreme", "5301412", "101402"),
]
ITEM_TYPE_OLD, ITEM_TYPE_NEW = "21", "9"
USE_TYPE_FRAME = "4"                   # 照 80103 的 c7
report = []

# ---------- 1. AvatarFrameCfg 新建 ----------
p = T("Personalize__PersonalizeAvatarFrameCfg.tsv")
lines = read(p)
lines, tail = tail_split(lines)
rows = {l.split("\t")[0]: l.split("\t") for l in lines if l.split("\t")[0].isdigit()}
tpl = rows.get(TPL_FRAME)
assert tpl is not None, "找不到模板头像框 " + TPL_FRAME
assert tpl[ATTR_COL] == "20000", "模板 10017 的属性不是 20000，实为 %r" % tpl[ATTR_COL]
for fid, dk, _it, _sk in NEW_FRAMES:
    assert fid not in rows, "AvatarFrameCfg %s 已存在" % fid
for fid, dk, _it, _sk in NEW_FRAMES:
    f = list(tpl)
    f[0] = fid
    f[DK_COL] = dk                     # c2 来源 / c3 / c6 / c7 / c8 属性 全照模板
    lines.append("\t".join(f))
write(p, lines + tail)
report.append("AvatarFrameCfg 新建 %s（照模板 %s，属性沿用 %s）"
              % ("/".join(x[0] for x in NEW_FRAMES), TPL_FRAME, tpl[ATTR_COL]))

# ---------- 2. Item：type 21→9 + 补 c7/c8 ----------
p = T("Item__Item.tsv")
lines = read(p)
frame_of = {it: fid for fid, _dk, it, _sk in NEW_FRAMES}
hit = []
for i, l in enumerate(lines):
    f = l.split("\t")
    if f and f[0] in frame_of and len(f) > 8:
        assert f[4] == ITEM_TYPE_OLD, "道具%s type 不是 %s，实为 %r" % (f[0], ITEM_TYPE_OLD, f[4])
        assert not f[7].strip() and not f[8].strip(), "道具%s c7/c8 本来就有值：%r/%r" % (f[0], f[7], f[8])
        f[4] = ITEM_TYPE_NEW
        f[7] = USE_TYPE_FRAME
        f[8] = "%s|-1" % frame_of[f[0]]
        lines[i] = "\t".join(f)
        hit.append(f[0])
assert set(hit) == set(frame_of), "只改到 %s" % sorted(hit)
write(p, lines)
report.append("Item %s：type %s→%s，补 c7=%s / c8=<框ID>|-1"
              % ("/".join(sorted(hit)), ITEM_TYPE_OLD, ITEM_TYPE_NEW, USE_TYPE_FRAME))

# ---------- 3. i18n：获取来源描述 ----------
p = T("i18n/Text__Text.tsv")
lines = read(p)
L0, LN = 3, 16


def build_idx(ls):
    d = {}
    for i, l in enumerate(ls):
        for k in l.split("\t")[0].split("|"):
            k = k.strip()
            if k and k not in d:
                d[k] = i
    return d


idx = build_idx(lines)
langs = lines[0].split("\t")[L0:L0 + LN]
TPL_KEY = "TXT_PersonalizeAvatarFrameCfg_SourceDesc_%s" % TPL_FRAME
assert TPL_KEY in idx, "缺模板 i18n " + TPL_KEY
added = []
for fid, _dk, item, skin in NEW_FRAMES:
    key = "TXT_PersonalizeAvatarFrameCfg_SourceDesc_%s" % fid
    assert key not in idx, "%s 已存在" % key
    src_key = "TXT_HeroSkin_Name_%s" % skin
    assert src_key in idx, "缺 " + src_key
    src = lines[idx[src_key]].split("\t")
    row = list(lines[idx[TPL_KEY]].split("\t"))
    row[0] = key
    for j in range(LN):
        v = src[L0 + j].strip()
        assert v, "%s 第 %s 语为空" % (src_key, langs[j])
        parts = re.split(r"\s*[-–—·・]\s*", v)
        assert len(parts) >= 2, "%s 第 %s 语没有分隔符：%r" % (src_key, langs[j], v)
        skin_name = parts[0].strip()
        assert skin_name, "%s 第 %s 语第一段为空" % (src_key, langs[j])
        row[L0 + j] = skin_name
    lines.insert(idx[TPL_KEY] + 1, "\t".join(row))
    idx = build_idx(lines)
    added.append(key)
write(p, lines)
report.append("i18n 新建 %s（十六语由皮肤名第一段派生，零新翻译）" % "/".join(added))

# ---------- 反查 ----------
af = {l.split("\t")[0]: l.split("\t") for l in read(T("Personalize__PersonalizeAvatarFrameCfg.tsv"))
      if l.split("\t")[0].isdigit()}
it = {l.split("\t")[0]: l.split("\t") for l in read(T("Item__Item.tsv"))
      if l.split("\t")[0].isdigit()}
i18 = {}
for l in read(T("i18n/Text__Text.tsv")):
    for k in l.split("\t")[0].split("|"):
        i18.setdefault(k.strip(), l.split("\t"))

print("== 批次31（至尊头像框正规配法）完成 ==")
for x in report:
    print("  +", x)
print()
print("  反查(读盘)：")
for fid, dk, item, skin in NEW_FRAMES:
    a, i = af[fid], it[item]
    n = i18["TXT_PersonalizeAvatarFrameCfg_SourceDesc_%s" % fid]
    assert a[DK_COL] == dk and a[ATTR_COL] == "20000"
    assert i[4] == ITEM_TYPE_NEW and i[7] == USE_TYPE_FRAME and i[8] == "%s|-1" % fid
    print("     框%-7s 属性=%-8s DK=%s" % (fid, a[ATTR_COL], dk[:52]))
    print("        道具%-9s type=%-3s c7=%-3s c8=%-9s %s" % (item, i[4], i[7], i[8], i[1][:20]))
    print("        i18n cn=%-12s en=%s" % (n[3], n[4]))
print("""
⇒ 至尊套装三件现在的形态：
     高级皮肤 5304311/5301411  type=21（真皮肤，不动）
     主题头像框 5304312/5301412 type=9 + c7=4 + c8=<框ID>|-1   ← 本批
     头衔凭证 5304313/5301413  type=9 + c7=18 + c8=<头衔ID>|-1 ← 批次30""")
