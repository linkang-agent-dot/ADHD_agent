# -*- coding: utf-8 -*-
"""把异形件的成品图叠在它真实的格子分布上，核对"图的缺角"和"shape 的缺角"是否同侧。

为什么需要：之前验收只卡了包围盒长宽比，对矩形件够用，但异形件（带缺角的）
还要求图的轮廓缺角和 shape 缺角在同一侧，否则棋盘上一眼看出对不上。
用户实机发现 850232 铁船锚「应该 6 格却像只占 4 格」就是这个问题。
"""
import io
import os
import sys

from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

TSV = r"C:\X3\gdconfig-digocean\tsv\ActvDigKeys__ActvDigKeysTreasure.tsv"
ART = r"C:\x3-project\client\Assets\Res\UI\Spirits\ActvDigKeys\Treasures"
OUT = r"C:\Users\linkang\AppData\Local\Temp\claude\C--Users-linkang\370f9c64-deeb-400e-aa00-6e2c4017f339\scratchpad\shape_overlay.png"

# 宝物ID -> 落库DK号
DK = {"850232": "151106610", "850237": "151106615", "850238": "151106616",
      "850239": "151106617", "850240": "151106618"}
NAME = {"850232": "iron anchor", "850237": "flintlock", "850238": "searchlight",
        "850239": "blunderbuss", "850240": "boarding axe"}

shapes = {}
for line in io.open(TSV, encoding="utf-8"):
    c = line.rstrip("\r\n").split("\t")
    if c and c[0] in DK:
        shapes[c[0]] = [tuple(map(int, x.split(","))) for x in c[1].split(";")]

CELL = 110
PAD = 16
items = sorted(shapes)
W = len(items) * (3 * CELL + PAD * 2)
H = 4 * CELL + PAD * 2 + 30
sheet = Image.new("RGB", (W, H), (245, 245, 249))
dr = ImageDraw.Draw(sheet)

for i, tid in enumerate(items):
    cells = shapes[tid]
    R = max(r for r, _ in cells) + 1
    C = max(c for _, c in cells) + 1
    ox = i * (3 * CELL + PAD * 2) + PAD
    oy = PAD + 22
    dr.text((ox, PAD - 2), "%s %s  %dx%d %dcells" % (tid, NAME[tid], R, C, len(cells)),
            fill=(20, 20, 30))
    # 画格子：占用格填浅蓝、空格留白描虚线
    occ = set(cells)
    for r in range(R):
        for c in range(C):
            x0, y0 = ox + c * CELL, oy + r * CELL
            box = [x0, y0, x0 + CELL - 2, y0 + CELL - 2]
            if (r, c) in occ:
                dr.rectangle(box, fill=(196, 216, 240), outline=(90, 130, 180), width=2)
            else:
                dr.rectangle(box, outline=(215, 215, 220), width=1)
    # 叠图：按包围盒铺满（和游戏里 FitIconToFootprint 同规则：正方形边长=长边）
    p = os.path.join(ART, DK[tid] + ".png")
    im = Image.open(p).convert("RGBA")
    bb = im.getbbox()
    if bb:
        im = im.crop(bb)
    side = max(R, C) * CELL
    scale = min(side / im.width, side / im.height)
    nw, nh = int(im.width * scale), int(im.height * scale)
    im = im.resize((max(1, nw), max(1, nh)), Image.LANCZOS)
    # 居中到包围盒区域
    bw, bh = C * CELL, R * CELL
    px = ox + (bw - nw) // 2
    py = oy + (bh - nh) // 2
    sheet.paste(im, (px, py), im)

sheet.save(OUT)
print("saved", OUT, sheet.size)
