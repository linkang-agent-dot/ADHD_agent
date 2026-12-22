# -*- coding: utf-8 -*-
"""船体水花：绿幕抠图（外圈 + 椭圆中间都是绿，去面积 >2000 的强绿连通块）→ 裁 bbox → 缩到 320 宽。产物 _FINAL_可落库/img_regatta_hull_foam.png"""
import os
import numpy as np
from PIL import Image
from scipy import ndimage

im = np.asarray(Image.open('raw/hullfoam_raw.png').convert('RGB')).astype(np.float32)
r, g, b = im[..., 0], im[..., 1], im[..., 2]
gr = g - np.maximum(r, b)
strong = gr > 50
lab, n = ndimage.label(strong)
sizes = ndimage.sum(strong, lab, range(1, n + 1))
bg = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s > 2000])
near = ndimage.binary_dilation(bg, iterations=3) & ~bg
a = np.ones(gr.shape, np.float32)
a[bg] = 0
a[near] = np.clip(1 - (gr[near] - 10) / 45.0, 0, 1)
band = ndimage.binary_dilation(bg, iterations=6) & ~bg
g2 = np.where(band, np.minimum(g, np.maximum(r, b)), g)
out = Image.fromarray(np.dstack([r, g2, b, a * 255]).clip(0, 255).astype(np.uint8), 'RGBA')
ys, xs = np.where(a > 0.05)
out = out.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
w = 320
out = out.resize((w, round(out.height * w / out.width)), Image.LANCZOS)
os.makedirs('_FINAL_可落库', exist_ok=True)
out.save('_FINAL_可落库/img_regatta_hull_foam.png')
prev = Image.new('RGBA', (out.width + 40, out.height + 40), (35, 140, 190, 255))
prev.alpha_composite(out, (20, 20))
prev.convert('RGB').resize((prev.width * 2, prev.height * 2)).save('预览.png')
print(out.size)
