"""联系表（固定机位版）：渲染格子一律原尺寸贴（render_fixed.py 出的图同 ortho / 同中心 / 同分辨率 ⇒ 人物大小一致，不再缩放）；
只有第一行的立绘 / 首帧这类 2D 参考按格子等比缩放。
python mk_contact_sheet_fixed.py <spec.json> <out.jpg>
spec = {"title": str, "cell": 300, "rows": [{"name": str, "note": str, "cells": [{"img": path, "fit": bool, "cap": str}]}]}"""
import sys, json
from PIL import Image, ImageDraw, ImageFont
spec = json.load(open(sys.argv[1], encoding='utf-8')); out = sys.argv[2]
C = spec.get('cell', 300); LW = 230; PAD = 8; CAP = 24
font = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 22); small = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 15)
def tile(p, fit):
    im = Image.open(p).convert('RGBA'); t = Image.new('RGBA', (C, C), (236, 236, 240, 255))
    if fit:
        bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im); im = bg; im.thumbnail((C, C))
    elif im.size != (C, C): raise SystemExit(f'固定机位格子尺寸不一致: {p} {im.size}')
    t.alpha_composite(im, ((C - im.width) // 2, (C - im.height) // 2)); return t
rows = spec['rows']; ncol = max(len(r['cells']) for r in rows)
W = LW + ncol * (C + PAD) + PAD; H = 70 + len(rows) * (C + CAP + PAD) + PAD
sh = Image.new('RGB', (W, H), (250, 250, 250)); d = ImageDraw.Draw(sh)
d.text((PAD, 18), spec['title'], fill=(30, 30, 30), font=font)
for ri, r in enumerate(rows):
    y = 70 + ri * (C + CAP + PAD)
    d.text((PAD, y + 8), r['name'], fill=(20, 20, 20), font=font); yy = y + 44
    for line in r.get('note', '').split('\n'):
        d.text((PAD, yy), line, fill=(90, 90, 90), font=small); yy += 20
    for ci, c in enumerate(r['cells']):
        x = LW + ci * (C + PAD); sh.paste(tile(c['img'], c.get('fit', False)).convert('RGB'), (x, y))
        if c.get('cap'): d.text((x + 4, y + C + 2), c['cap'], fill=(60, 60, 60), font=small)
sh.save(out, quality=88); print('SHEET', out, sh.size)
