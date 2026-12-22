"""按色相区间把万圣贴图换成圣诞配色（逐像素，不动 UV 布局/alpha）。
用法: python recolor_xmas.py <in.tga/png> <out.png>
映射：橙(南瓜)→红  紫(木头)→墨绿  粉/洋红(糖)→红白  蓝(糖)→金  绿(常春藤)→深冬青绿
"""
import sys, numpy as np
from PIL import Image
src, dst = sys.argv[1:3]
im = Image.open(src); has_a = im.mode == 'RGBA'
rgba = np.array(im.convert('RGBA')).astype(np.float32) / 255
rgb = rgba[..., :3]
import colorsys
hsv = np.array(Image.fromarray((rgb * 255).astype(np.uint8)).convert('HSV')).astype(np.float32) / 255
h, s, v = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
H, S, V = h.copy(), s.copy(), v.copy()
sat = s > 0.18
def band(lo, hi): return sat & (h >= lo) & (h < hi)
orange = band(8, 48);   H[orange] = 356; S[orange] = np.clip(s[orange] * 1.1, 0, 1); V[orange] = v[orange] * 0.86
yellow = band(48, 62);  H[yellow] = 44                                   # 金边略偏暖金
leaf   = band(62, 165); H[leaf] = 138; S[leaf] = np.clip(s[leaf] * 1.05, 0, 1); V[leaf] = v[leaf] * 0.72
blue   = band(185, 245); H[blue] = 46; S[blue] = np.clip(s[blue] * 0.9, 0, 1); V[blue] = np.clip(v[blue] * 1.15, 0, 1)
purple = band(245, 300); H[purple] = 150; S[purple] = np.clip(s[purple] * 0.95, 0, 1); V[purple] = v[purple] * 0.62
pink   = band(300, 352); H[pink] = 358; S[pink] = np.clip(s[pink] * 1.2, 0, 1)
# 低饱和紫灰木纹（s<=0.18 但偏紫）也拉到绿灰，避免残留紫
grey_purple = (~sat) & (h >= 230) & (h < 310) & (s > 0.06); H[grey_purple] = 150
out = np.stack([H / 360, S, V], -1)
rgb2 = np.array(Image.fromarray((out * 255).round().astype(np.uint8), 'HSV').convert('RGB'))
res = np.concatenate([rgb2, (rgba[..., 3:] * 255).astype(np.uint8)], -1)
Image.fromarray(res, 'RGBA' if has_a else 'RGBA').convert('RGBA' if has_a else 'RGB').save(dst)
print('saved', dst, {k: int(m.sum()) for k, m in dict(orange=orange, leaf=leaf, blue=blue, purple=purple, pink=pink).items()})
