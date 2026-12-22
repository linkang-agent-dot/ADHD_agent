# -*- coding: utf-8 -*-
"""3735 黑五商店界面 配置第二轮（2026-11-04，配置审查 must-check-067）：HUD 入口图改用 124×136 规格图。
UIGiftPack 的 HUD 图标位：链式礼包读 ChainPack.Icon、单礼包读 Pack.Head，同一个 124×136 槽位；512×512 大宝箱塞进去会变形。
- ChainPack 950~952 Icon: chest_<期> → hud_<期>
- Pack 3735001~009 Head: chest_<期> → hud_<期>；RoleImg(DK_角色立绘，原为空) → chest_<期>（商店界面中央展台大宝箱改读它）
在 apply_ui_dk.py 之后执行。列按第 6 行英文表头定位，改前断言旧值。用法: python -X utf8 apply_ui_dk_hud.py <WT根>"""
import sys, io, os, csv

WT = sys.argv[1]
P = "DK_img_Activity_bf_special_"
K = ["siren", "hero", "ship"]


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


edit("Pack__ChainPack.tsv", {950 + p: {"Icon": (P + "chest_" + K[p], P + "hud_" + K[p])} for p in range(3)})
edit("Pack__Pack.tsv", {3735001 + p * 3 + t: {"Head": (P + "chest_" + K[p], P + "hud_" + K[p]), "RoleImg": ("", P + "chest_" + K[p])}
                        for p in range(3) for t in range(3)})
