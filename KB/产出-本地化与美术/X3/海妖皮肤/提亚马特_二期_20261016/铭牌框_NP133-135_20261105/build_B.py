# -*- coding: utf-8 -*-
"""候选B：gpt EDIT 绿幕原图 → 确定性绿幕抠图（chroma_cut.cut）→ 去尖角（detail_remove_tail 同法，自动测参）→ 存 _raw/B_notail/
用法：python build_B.py <raw.png> <key>"""
import sys, os, importlib.util
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('cc', r'C:/ADHD_agent/KB/产出-本地化与美术/X3/远航赛_任务框去角花_20261021/AI重出/chroma_cut.py')
cc = importlib.util.module_from_spec(spec); spec.loader.exec_module(cc)
raw, key = sys.argv[1], sys.argv[2]
im = cc.cut(raw)
if not isinstance(im, Image.Image):
    im = Image.fromarray(im)
# 角饰围出来的封闭绿幕口袋（不和画布外缘连通，chroma_cut 的 flood-fill 抠不到）：强绿连通块面积 >300px 一律当背景
from scipy import ndimage
_a = np.array(im).astype(np.float32)
_gr = _a[..., 1] - np.maximum(_a[..., 0], _a[..., 2])
_lab, _n = ndimage.label(_gr > 60)
_sz = ndimage.sum(np.ones_like(_gr), _lab, range(1, _n + 1))
_pocket = np.isin(_lab, [i + 1 for i, v in enumerate(_sz) if v > 300])
_near = ndimage.binary_dilation(_pocket, iterations=3) & ~_pocket
_a[..., 3][_pocket] = 0
_a[..., 3][_near] = np.minimum(_a[..., 3][_near], np.clip(1 - (_gr[_near] - 10) / 50.0, 0, 1) * 255)
_band = ndimage.binary_dilation(_pocket, iterations=6) & ~_pocket
_a[..., 1] = np.where(_band, np.minimum(_a[..., 1], np.maximum(_a[..., 0], _a[..., 2])), _a[..., 1])
print('green pockets removed:', int(_pocket.sum()), 'px')
im = Image.fromarray(_a.clip(0, 255).astype(np.uint8), 'RGBA')
a = np.array(im.getchannel('A')) > 8
im = im.crop(Image.fromarray((a * 255).astype('uint8')).getbbox())
os.makedirs(os.path.join(HERE, '_raw', 'B_cut'), exist_ok=True)
out = os.path.join(HERE, '_raw', 'B_cut', f'B_{key}_cut.png')
im.save(out)
print(out, im.size)

# ---- 去尖角（自动测参，同 detail_remove_tail.py 的条带覆盖法）----
arr = np.array(im)
A_ = arr[:, :, 3] > 128
H, W = A_.shape
rm = np.array([(W - 1 - np.argmax(r[::-1])) if r.any() else -1 for r in A_])
fill = A_.sum(1); body = fill >= fill.max() * 0.6
tol = max(2, W // 120)
mid = [y for y in range(int(H * 0.2), int(H * 0.8)) if body[y]]
vals = np.sort(rm[mid]); R = int(np.median(vals[:max(5, len(vals) // 6)]))
y0 = next(y for y in range(H) if body[y] and rm[y] > R + tol)
y1 = y0
while y1 + 1 < H and rm[y1 + 1] > R + tol: y1 += 1
ref = y1 + 1
while not (body[ref] and abs(rm[ref] - R) <= tol): ref += 1
ref += 3
m = W // 32  # 只覆盖右边框本身（+少量内沿），避免把面板纹理/角饰拉成竖条
o = arr.copy()
for y in range(y0, y1 + 1):
    o[y, R - m:] = arr[ref, R - m:]
os.makedirs(os.path.join(HERE, '_raw', 'B_notail'), exist_ok=True)
p2 = os.path.join(HERE, '_raw', 'B_notail', f'B_{key}_notail.png')
Image.fromarray(o).save(p2)
print('notail', p2, f'R={R} tail {y0}-{y1} ref={ref} x0={R-m}')
