#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
contact_sheet.py — 给一批图产出「编号缩略图总览」，交付时让人一眼分清哪张是哪张

为什么需要
----------
AI 出图会堆出一堆文件名高度相似的版本（v1/v2/v3/alt1/_2x/_clean...），
交付时对方**肉眼分不清**（2026-09-10 实测用户原话：「真看不出来」）。
把定稿件复制进 `_FINAL_*\\` 并编号命名之后，再配一张总览图，才算交付完成。

特性
----
- 透明件自动铺**棋盘格底**（不铺的话透明区会和白底融成一片，看不出边界）
- 每格左上角编号徽章：绿=已定稿，橙=文件名含「待确认」
- 格子下方标 尺寸 / 色彩模式 / 是否透明
- 中文标题与说明用系统中文字体（msyh/simhei），没有则退回默认字体

用法
----
  # 默认扫目录下 0*.png（配合 01_/02_ 编号命名）
  python contact_sheet.py --dir "<交付目录>" --title "XX 可落库件总览"

  # 自定义匹配与列数
  python contact_sheet.py --dir D:\\out --glob "*.png" --cols 3 --out D:\\out\\总览.png

配套约定（交付三件套）
----------------------
  <产出目录>\\_FINAL_可落库\\   ← copy 不是 move，源目录保留过程件与废弃件
      01_xxx.png ... 08_xxx.png  ← 编号命名
      _预览图.png                ← 本脚本产出
      _清单.md                   ← 逐项：文件/尺寸/用途/源文件/落库注意
"""
from __future__ import annotations
import argparse, glob, os, sys
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
from PIL import Image, ImageDraw, ImageFont

CJK_FONTS = (r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simhei.ttf",
             r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\simsun.ttc")


def font(sz):
    for p in CJK_FONTS:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, sz)
            except Exception:
                pass
    return ImageFont.load_default()


def checker(size, s=16, a=(238, 238, 238), b=(214, 214, 214)):
    im = Image.new("RGB", size, a)
    d = ImageDraw.Draw(im)
    for y in range(0, size[1], s):
        for x in range(0, size[0], s):
            if (x // s + y // s) % 2:
                d.rectangle([x, y, x + s - 1, y + s - 1], fill=b)
    return im


def build(files, out, title, cols=4, cell=(380, 520), pending_kw="待确认"):
    CELL_W, CELL_H = cell
    PAD, CAP, HEAD = 18, 74, 56
    rows = (len(files) + cols - 1) // cols
    W = cols * (CELL_W + PAD) + PAD
    H = rows * (CELL_H + CAP + PAD) + PAD + HEAD

    F_TITLE, F_NUM, F_CAP, F_SUB = font(30), font(34), font(19), font(16)
    sheet = Image.new("RGB", (W, H), (252, 252, 252))
    dr = ImageDraw.Draw(sheet)
    dr.text((PAD, 14), title, font=F_TITLE, fill=(24, 24, 24))

    for i, fp in enumerate(files):
        r, c = divmod(i, cols)
        x0 = PAD + c * (CELL_W + PAD)
        y0 = HEAD + PAD + r * (CELL_H + CAP + PAD)
        im = Image.open(fp)
        transparent = (im.mode in ("RGBA", "LA"))
        bg = checker((CELL_W, CELL_H)) if transparent else Image.new("RGB", (CELL_W, CELL_H), (255, 255, 255))
        th = im.copy()
        th.thumbnail((CELL_W - 16, CELL_H - 16), Image.LANCZOS)
        bg.paste(th, ((CELL_W - th.width) // 2, (CELL_H - th.height) // 2),
                 th if transparent else None)
        sheet.paste(bg, (x0, y0))
        dr.rectangle([x0, y0, x0 + CELL_W, y0 + CELL_H], outline=(200, 200, 200), width=2)

        name = os.path.basename(fp)
        num = name.split("_")[0][:3]
        pending = pending_kw in name
        dr.rectangle([x0, y0, x0 + 62, y0 + 44], fill=(218, 132, 24) if pending else (34, 122, 62))
        dr.text((x0 + 14, y0 + 4), num, font=F_NUM, fill=(255, 255, 255))

        label = name.split("_", 1)[-1].replace(".png", "").replace("_", " ")
        dr.text((x0 + 2, y0 + CELL_H + 6), label[:30], font=F_CAP, fill=(20, 20, 20))
        sub = "%dx%d · %s%s" % (im.size[0], im.size[1], im.mode, " · 透明" if transparent else "")
        if pending:
            sub += "  ← 待确认"
        dr.text((x0 + 2, y0 + CELL_H + 32), sub, font=F_SUB,
                fill=(190, 110, 10) if pending else (110, 110, 110))

    sheet.save(out)
    return sheet.size


def main():
    ap = argparse.ArgumentParser(description="给一批图产出编号缩略图总览")
    ap.add_argument("--dir", required=True, help="交付目录")
    ap.add_argument("--glob", default="0*.png", help="匹配模式，默认 0*.png（配合编号命名）")
    ap.add_argument("--out", help="输出路径，默认 <dir>/_预览图.png")
    ap.add_argument("--title", default="可落库件总览")
    ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("--cell", default="380x520", help="单格像素，默认 380x520")
    a = ap.parse_args()

    files = sorted(glob.glob(os.path.join(a.dir, a.glob)))
    if not files:
        print("[contact_sheet] 没匹配到文件：%s / %s" % (a.dir, a.glob))
        return 1
    w, h = (int(x) for x in a.cell.lower().split("x"))
    out = a.out or os.path.join(a.dir, "_预览图.png")
    size = build(files, out, a.title, a.cols, (w, h))
    print("[contact_sheet] %d 张 → %s %s" % (len(files), out, size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
