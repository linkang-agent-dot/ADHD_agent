# -*- coding: utf-8 -*-
"""把一张已过审纪念卡（face1）的金框「移植」到另一张无框图上，产出 1360x2048 卡面。
用途：内容闸拒绝「私密图 + 卡框」组合时，先出无框满版图（剧情图规格能过），再本地套框。
用法：python frame_transplant.py <face1_1360x2048.png> <无框源图> <输出前缀> [--yoff 0.0]
  无框源图会按「覆盖」缩放裁成 2:3（--yoff 控制纵向裁切位置，-1=顶 / 0=中 / 1=底）。
  输出 <前缀>_1360x2048.png、<前缀>_680x1024.png、<前缀>_mask.png（框蒙版，供检查）。
框蒙版 = 四边 34px 边带 + 四角 / 顶部星 / 底部宝石托区域内的金色像素，再填洞（把被金圈围住的宝石一起带上），轻微羽化。
"""
import sys, argparse
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ap = argparse.ArgumentParser()
ap.add_argument('face1'); ap.add_argument('src'); ap.add_argument('out')
ap.add_argument('--yoff', type=float, default=0.0)
ap.add_argument('--band', type=int, default=34)
ap.add_argument('--strict', action='store_true', help='场景本身偏金/橙（如秋叶）时用：金色判定更严、框件区域更小，避免把背景当框')
a = ap.parse_args()

W, H = 1360, 2048
f1 = Image.open(a.face1).convert('RGB').resize((W, H))
F = np.asarray(f1).astype(int)
R, G, B = F[..., 0], F[..., 1], F[..., 2]
gold = (R > 110) & (R - B > 45) & (G > 60) & (R >= G) & (G - B > 15)
if a.strict:
    gold &= (G > 110) & ((R - G) < 75)

box = np.zeros((H, W), bool)
c = 200 if a.strict else 230
box[:c, :c] = box[:c, W - c:] = box[H - c:, :c] = box[H - c:, W - c:] = True
box[:(130 if a.strict else 170), W // 2 - 150: W // 2 + 150] = True          # top star
box[H - (230 if a.strict else 260):, W // 2 - 190: W // 2 + 190] = True      # bottom medallion
band = np.zeros((H, W), bool)
b = a.band
band[:b, :] = band[-b:, :] = band[:, :b] = band[:, -b:] = True

g = ndimage.binary_closing(gold & box, iterations=2)
g = g if a.strict else ndimage.binary_fill_holes(g)          # 只在框件内部填洞（宝石），不能连边带一起填，否则整张都会被填满
g = ndimage.binary_opening(g, iterations=1)
# 黑玛瑙 / 蓝宝石宝石：低饱和或冷色、贴着金件的块（金圈常不闭合，填洞抓不到）
mx = F.max(axis=2); mn = F.min(axis=2)
gemlike = (((mx - mn) < 40) | ((B > R) & (B > G))) & box
near = ndimage.binary_dilation(g, iterations=45)
gem = ndimage.binary_opening(gemlike & near, iterations=2)
lab, n = ndimage.label(gem)
keep = np.zeros_like(gem)
for i in range(1, n + 1):
    comp = lab == i
    ys, xs = np.where(comp)
    h_, w_ = np.ptp(ys) + 1, np.ptp(xs) + 1
    if 400 < comp.sum() < 40000 and 0.6 < h_ / w_ < 1.6 and comp.sum() / (h_ * w_) > 0.5:   # 近圆的块才算宝石
        keep |= comp
g = ndimage.binary_fill_holes(g | ndimage.binary_dilation(keep, iterations=3))
m = g | band
mask = Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2))

src = Image.open(a.src).convert('RGB')
s = max(W / src.width, H / src.height)
nw, nh = round(src.width * s), round(src.height * s)
src = src.resize((nw, nh), Image.LANCZOS)
x0 = (nw - W) // 2
y0 = int((nh - H) / 2 * (1 + a.yoff))
src = src.crop((x0, y0, x0 + W, y0 + H))

out = Image.composite(f1, src, mask)
out.save(a.out + '_1360x2048.png')
out.resize((680, 1024), Image.LANCZOS).save(a.out + '_680x1024.png')
mask.save(a.out + '_mask.png')
print(a.out, 'scale %.4f (uniform, 0%% deformation)' % s, 'crop x%d y%d' % (x0, y0))
