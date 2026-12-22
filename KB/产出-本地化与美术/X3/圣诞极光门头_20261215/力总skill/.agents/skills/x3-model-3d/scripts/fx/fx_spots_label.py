# 给 fx_spots.py 的渲染加编号与图例：python fx_spots_label.py <spots 目录> <输出 jpg> <标题>
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

D, OUTJ, TITLE = sys.argv[1], sys.argv[2], sys.argv[3]
info = json.load(open(os.path.join(D, "spots.json"), encoding="utf-8"))
f = ImageFont.truetype("C:/Windows/Fonts/msyhbd.ttc", 26)
fs = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 22)
COL = {"idle": (255, 190, 30), "walk": (30, 200, 255), "atk": (255, 60, 60)}
CAT = {"idle": "常驻", "walk": "行进", "atk": "攻击"}
cat_of = {n: (c, lab) for n, c, lab in info["spots"]}
tiles = []
for view in info["views"]:   # 按 spots.json 里实际渲了哪些机位来拼（hero / rear，或 hero / map）
    im = Image.open(os.path.join(D, "spots_%s.png" % view)).convert("RGB")
    d = ImageDraw.Draw(im)
    for n, x, y, z in info["views"][view]:
        c, lab = cat_of[n]
        tx, ty = x + 16, y - 34
        d.rectangle((tx - 4, ty - 2, tx + 30, ty + 30), fill=(0, 0, 0))
        d.text((tx, ty), str(n), fill=COL[c], font=f)
    tiles.append(im)
W = 1000
legend_h = 40 + 30 * ((len(info["spots"]) + 1) // 2)
sheet = Image.new("RGB", (W * 2, W + 50 + legend_h), (20, 22, 28))
d = ImageDraw.Draw(sheet)
d.text((12, 10), TITLE, fill=(240, 230, 200), font=f)
for i, im in enumerate(tiles):
    sheet.paste(im, (i * W, 50))
for i, (n, c, lab) in enumerate(info["spots"]):
    x = 20 + (i % 2) * W
    y = W + 60 + (i // 2) * 30
    d.text((x, y), "%d  [%s]  %s" % (n, CAT[c], lab), fill=COL[c], font=fs)
sheet.save(OUTJ, quality=88)
print("LABEL", OUTJ)
