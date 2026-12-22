# 给 prep_rig.py 的正交三视图画世界坐标刻度（每 0.5 m 一条，整米加粗标数字），拼成一张：python grid_overlay.py <prep 输出目录> <输出 jpg>
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

D, OUTJ = sys.argv[1], sys.argv[2]
meta = json.load(open(os.path.join(D, "ortho_meta.json")))
ppm = meta["res"] / meta["ortho"]
mid = dict(zip("xyz", meta["mid"]))
font = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 22)
tiles = []
for name in ("side", "top", "front"):
    im = Image.open(os.path.join(D, "ortho_%s.png" % name)).convert("RGB")
    d = ImageDraw.Draw(im)
    W = im.width
    (hax, hs), (vax, vs) = meta["views"][name]["h"], meta["views"][name]["v"]
    c_h, c_v = mid[hax], mid[vax]
    half = meta["ortho"] / 2
    v = -10.0
    while v <= 10.0:
        px = W / 2 + (v - c_h) * hs * ppm
        py = W / 2 - (v - c_v) * vs * ppm
        major = abs(v - round(v)) < 1e-6
        colr = (220, 40, 40) if major else (240, 150, 150)
        if 0 <= px < W:
            d.line([(px, 0), (px, W)], fill=colr, width=2 if major else 1)
            if major:
                d.text((px + 3, 4), "%s=%g" % (hax, v), fill=(200, 0, 0), font=font)
        colr2 = (40, 90, 220) if major else (150, 180, 240)
        if 0 <= py < W:
            d.line([(0, py), (W, py)], fill=colr2, width=2 if major else 1)
            if major:
                d.text((4, py + 2), "%s=%g" % (vax, v), fill=(0, 40, 200), font=font)
        v += 0.5
    d.text((W - 260, W - 34), {"side": "侧视（从 +X 看，右=+Y 头）", "top": "顶视（右=+X，上=+Y）", "front": "前视（从 +Y 看，右=-X）"}[name],
           fill=(0, 0, 0), font=font)
    tiles.append(im)
S = 1000
sheet = Image.new("RGB", (S * 3, S), (255, 255, 255))
for i, im in enumerate(tiles):
    sheet.paste(im.resize((S, S)), (i * S, 0))
sheet.save(OUTJ, quality=90)
print("GRID", OUTJ)
