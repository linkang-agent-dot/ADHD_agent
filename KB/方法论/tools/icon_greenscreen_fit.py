# -*- coding: utf-8 -*-
"""绿幕图标 → 透明 PNG，并按参考件的主体框对齐（尺寸/边距与现役同族件一致）。

用法：python icon_greenscreen_fit.py <raw.png> <out.png> --ref <现役同族件.png>

①软色键（绿色主导度越高越透明）+ 去溢色；②裁主体 bbox；③等比缩放到与参考件主体 bbox 同宽或同高（取较小倍率），
放到参考件主体 bbox 中心处，画布尺寸=参考件尺寸。打印参考/新件 bbox 与透明率。
"""
import argparse
import numpy as np
from PIL import Image


def bbox(a, thr=24):
    ys, xs = np.where(a > thr)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('dst'); ap.add_argument('--ref', required=True)
a = ap.parse_args()
px = np.array(Image.open(a.src).convert('RGB')).astype(float)
r, g, b = px[..., 0], px[..., 1], px[..., 2]
dom = g - np.maximum(r, b)
alpha = 1 - np.clip((dom - 25) / 80, 0, 1)
g2 = np.where(dom > 0, np.maximum(r, b), g)
im = Image.fromarray(np.dstack([r, g2, b, alpha * 255]).clip(0, 255).astype(np.uint8), 'RGBA')
im = im.crop(bbox(np.array(im)[:, :, 3]))
ref = Image.open(a.ref).convert('RGBA')
rb = bbox(np.array(ref)[:, :, 3])
rw, rh = rb[2] - rb[0], rb[3] - rb[1]
s = min(rw / im.width, rh / im.height)
im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
out = Image.new('RGBA', ref.size, (0, 0, 0, 0))
cx, cy = (rb[0] + rb[2]) // 2, (rb[1] + rb[3]) // 2
out.alpha_composite(im, (cx - im.width // 2, cy - im.height // 2))
out.save(a.dst)
al = np.array(out)[:, :, 3]
print('%s ref_bbox=%s new_bbox=%s transparent=%.0f%%' % (a.dst.replace(chr(92), '/').split('/')[-1], rb, bbox(al), (al < 10).mean() * 100))
