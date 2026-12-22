# 拼对比图：python make_sheet.py <概念图> <渲染目录> <输出 jpg> [标题]
# 概念图 + 8 个方位 + 大地图俯 50° ×2，每行 6 格（缺的跳过）
import os
import sys

from PIL import Image, ImageDraw

concept, rdir, out = sys.argv[1], sys.argv[2], sys.argv[3]
title = sys.argv[4] if len(sys.argv) > 4 else ""
S = 384
names = sorted(f for f in os.listdir(rdir) if f.startswith("az") and f.endswith(".png"))
maps = sorted(f for f in os.listdir(rdir) if f.startswith("map_") and f.endswith(".png"))
tiles = [("concept", Image.open(concept).convert("RGB"))] + [(n[:-4], Image.open(os.path.join(rdir, n)).convert("RGB")) for n in names + maps]
cols = 6
rows = (len(tiles) + cols - 1) // cols
sheet = Image.new("RGB", (cols * S, rows * S + (28 if title else 0)), (24, 28, 34))
d = ImageDraw.Draw(sheet)
y0 = 28 if title else 0
if title:
    d.text((8, 6), title, fill=(230, 230, 230))
for i, (lab, im) in enumerate(tiles):
    im = im.resize((S, S))
    x, y = (i % cols) * S, y0 + (i // cols) * S
    sheet.paste(im, (x, y))
    d.text((x + 6, y + 6), lab, fill=(255, 220, 120))
sheet.save(out, quality=88)
print("SHEET", out, sheet.size)
