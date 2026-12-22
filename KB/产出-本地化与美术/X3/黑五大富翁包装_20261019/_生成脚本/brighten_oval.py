# -*- coding: utf-8 -*-
"""棋盘背景本地提亮（不重出图）：椭圆平面按蒙版提亮到目标灰度，四周场景整体轻微提曝光。
用法: python brighten_oval.py <in.png> <out.png> [--target 22] [--gamma 0.88]
- 蒙版 = 从画面中心按颜色容差连通扩散出的平坦区（自动停在椭圆金边内），补洞 → 内缩 3px → 羽化 4px，金边本身不动。
- 椭圆内：RGB 等比放大（保色相，深酒红不变灰），使灰度均值 = target。
- 四周：gamma 提亮（暗部抬得多、高光几乎不动，避免烛光过曝）。
"""
import sys, argparse
import numpy as np
from PIL import Image
from scipy import ndimage
sys.stdout.reconfigure(encoding='utf-8')
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('dst')
ap.add_argument('--target', type=float, default=22); ap.add_argument('--gamma', type=float, default=0.88)
ap.add_argument('--mask-out')
a = ap.parse_args()
im = np.array(Image.open(a.src).convert('RGB')).astype(np.float64)
H, W, _ = im.shape
sm = ndimage.uniform_filter(im, size=(5, 5, 1))
c = sm[H // 2 - 40:H // 2 + 40, W // 2 - 40:W // 2 + 40].reshape(-1, 3).mean(0)
near = np.abs(sm - c).max(2) < 14
lab, _ = ndimage.label(near)
m = lab == lab[H // 2, W // 2]
m = ndimage.binary_fill_holes(m)
m = ndimage.binary_erosion(m, iterations=3)
mask = ndimage.gaussian_filter(m.astype(np.float64), 2.0)[:, :, None]
L = lambda x: (0.299 * x[..., 0] + 0.587 * x[..., 1] + 0.114 * x[..., 2])
cur = L(im)[m].mean()
k = a.target / cur
inner = np.clip(im * k, 0, 255)
outer = 255.0 * (im / 255.0) ** a.gamma
out = inner * mask + outer * (1 - mask)
res = Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8))
res.save(a.dst)
if a.mask_out:
    Image.fromarray((m * 255).astype(np.uint8)).save(a.mask_out)
Lo = L(np.array(res).astype(float))
print('mask area %.1f%%  oval L %.1f -> %.1f (k=%.2f)  oval std %.2f  whole mean %.1f -> %.1f' % (
    m.mean() * 100, cur, Lo[m].mean(), k, Lo[m].std(), L(im).mean(), Lo.mean()))
