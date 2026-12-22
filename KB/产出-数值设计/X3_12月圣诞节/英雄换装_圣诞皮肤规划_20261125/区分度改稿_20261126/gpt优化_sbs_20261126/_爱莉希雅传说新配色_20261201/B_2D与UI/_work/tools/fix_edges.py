"""key_master.py 之后的边缘中性化：本案主体边缘全是银白发/白毛/白手套/冰蓝缎（都不含绿、不含品红），
所以边带（半透明像素 + 离透明区 <=5px 的像素）里凡是偏绿或偏品红的杂色，一律把色度压回最近确定前景的色相，亮度保留。alpha 不动。"""
import os, numpy as np
from PIL import Image
from scipy import ndimage
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace(chr(92), '/')
P = B + '/ELB/ELB_master_rgba_1536x2048.png'
im = np.array(Image.open(P)).astype(np.float32); rgb, a = im[..., :3], im[..., 3]
dist = ndimage.distance_transform_edt(a > 8)
band = (a > 0) & ((a < 250) | (dist <= 5))
gm = rgb[..., 1] - (rgb[..., 0] + rgb[..., 2]) / 2          # >0 偏绿  <0 偏品红
inner = (a >= 250) & (dist > 5)
_, (iy, ix) = ndimage.distance_transform_edt(~inner, return_indices=True)
F = ndimage.uniform_filter(np.where(inner[..., None], rgb, 0), (7, 7, 1)) / np.maximum(ndimage.uniform_filter(inner.astype(np.float32), 7), 1e-3)[..., None]
F = np.where(inner[..., None], F, 0)[iy, ix]
gmF = F[..., 1] - (F[..., 0] + F[..., 2]) / 2
bad = band & ((gm - gmF > 5) | (gm - gmF < -7))
lum = rgb.mean(2, keepdims=True); lf = np.maximum(F.mean(2, keepdims=True), 1)
fix = np.clip(F * (lum / lf), 0, 255)
# 太暗的反解色（细发丝被算成深色）抬到邻近前景亮度的 0.75
low = bad & (lum[..., 0] < 0.75 * lf[..., 0]) & (lf[..., 0] > 150)
fix[low] = np.clip(F[low] * 0.8, 0, 255)
rgb[bad] = fix[bad]
rgb[a == 0] = 0
solid = a > 12
_, (jy, jx) = ndimage.distance_transform_edt(~solid, return_indices=True)
rgb2 = rgb[jy, jx]; rgb = np.where((a > 0)[..., None] & ~solid[..., None], rgb2, rgb)
Image.fromarray(np.dstack([rgb, a]).round().astype(np.uint8), 'RGBA').save(P)
semi = (a > 0) & (a < 250); g = rgb
print('fixed px', int(bad.sum()), 'low', int(low.sum()), 'green_excess_semi', round(float(np.clip(g[..., 1] - np.maximum(g[..., 0], g[..., 2]), 0, None)[semi].mean()), 2))
# 第二遍：全图任何「G 同时高于 R 和 B」的像素（本配色里不存在真绿）把 G 压到 max(R,B)
im = np.array(Image.open(P)).astype(np.float32)
lim = np.maximum(im[..., 0], im[..., 2]); g2 = (im[..., 3] > 0) & (im[..., 1] > lim + 2)
im[..., 1] = np.where(g2, lim, im[..., 1])
Image.fromarray(im.round().astype(np.uint8), 'RGBA').save(P)
print('pass2 green px', int(g2.sum()))
