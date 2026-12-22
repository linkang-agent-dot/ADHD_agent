# -*- coding: utf-8 -*-
"""3735 黑五特惠专属界面：配置侧接图 + 开皮肤（2026-11-04）。
- ChainPack 950/951/952：Icon(HUD 入口图) = 各期开盖大宝箱 DK；CustomParameters 追加 [5]=0,[6]=0,[7]=1
  （[7]=界面风格，1=黑金商店场景，见 GiftConst.CHAIN_PACK_STYLE_BLACK_FRIDAY_SHOP；[5][6] 是权益全买包，填 0=不启用）
- Pack 3735001~009：Head(礼包头图/HUD 礼包图) = 本期大宝箱；Icon = 档位合盖宝箱（精选/豪华/至尊，界面三格展示龛读它）
列一律按第 6 行英文表头定位；改前断言旧值。用法: python -X utf8 apply_ui_dk.py <WT根>"""
import sys, io, os, csv

WT = sys.argv[1]
P = "DK_img_Activity_bf_special_"
CHEST = [P + "chest_siren", P + "chest_hero", P + "chest_ship"]
TIER = [P + "tier1", P + "tier2", P + "tier3"]
OLD_DK = "DK_img_card_v2_pack_festival_t3"


def edit(fn, plan):
    path = os.path.join(WT, "gdconfig", "tsv", fn)
    raw = io.open(path, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in raw else "\n"
    hdr = list(csv.reader(io.StringIO(raw), delimiter="\t"))[5]
    lines = raw.split(nl)
    done = 0
    for i, l in enumerate(lines):
        f = l.split("\t")
        if not f[0].isdigit() or int(f[0]) not in plan:
            continue
        for col, (old, new) in plan[int(f[0])].items():
            c = hdr.index(col)
            assert f[c] == old, (fn, f[0], col, f[c], old)
            f[c] = new
        lines[i] = "\t".join(f); done += 1
    assert done == len(plan), (fn, done, len(plan))
    io.open(path, "w", encoding="utf-8", newline="").write(nl.join(lines))
    print(fn, "rows", done)


edit("Pack__ChainPack.tsv", {950 + k: {"Icon": (OLD_DK, CHEST[k]), "CustomParameters": ("5|0|0|0|2", "5|0|0|0|2|0|0|1")} for k in range(3)})
edit("Pack__Pack.tsv", {3735001 + p * 3 + t: {"Head": (OLD_DK, CHEST[p]), "Icon": (OLD_DK, TIER[t])} for p in range(3) for t in range(3)})
