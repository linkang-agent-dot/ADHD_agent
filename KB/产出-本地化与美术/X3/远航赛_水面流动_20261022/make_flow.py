# -*- coding: utf-8 -*-
"""远航赛航道水面流动层：AI 画的同画风海面（raw/sea_raw_alt1.png）→ 横向无缝 + 只留亮的波光做 alpha（白），游戏里每条航道一张 RawImage 横向慢慢滚。
用法：python make_flow.py → _FINAL_可落库/img_regatta_lane_flow.png（1024×276，宽高比=航道 1075×290）+ 预览 预览_平铺.png
"""
import os
import numpy as np
from PIL import Image

src = Image.open('raw/sea_raw_alt1.png').convert('RGB')
W0, H0 = src.size
band = src.crop((0, (H0 - 560) // 2, W0, (H0 - 560) // 2 + 560))   # 2048×560 ≈ 航道宽高比
a = np.asarray(band).astype(np.float32)
# AI 图自带横向条纹（逐行亮度跳变，10-22 实机看到航道上一道道横线）⇒ 每行减去「行均值 - 平滑后的行均值」
row = a.mean(axis=(1, 2))
k = 15
smooth = np.convolve(np.pad(row, k, mode='edge'), np.ones(2 * k + 1) / (2 * k + 1), 'valid')
a = a - (row - smooth)[:, None, None]
B = 300                                                                # 横向接缝过渡宽
W = a.shape[1] - B
out = a[:, :W].copy()
t = (np.arange(B) / B)[None, :, None]
out[:, :B] = a[:, :B] * t + a[:, W:W + B] * (1 - t)                  # 左端渐入右端多出来那段 ⇒ 首尾相接连续
L = out.mean(-1)
lo, hi = np.percentile(L, 62), np.percentile(L, 99.5)
alpha = np.clip((L - lo) / (hi - lo), 0, 1) ** 1.4
rgb = np.clip(out * 0.35 + 255 * 0.65, 0, 255)                         # 偏白带一点原色
img = Image.fromarray(np.dstack([rgb, alpha * 255]).astype(np.uint8), 'RGBA').resize((1024, 276), Image.LANCZOS)
os.makedirs('_FINAL_可落库', exist_ok=True)
img.save('_FINAL_可落库/img_regatta_lane_flow.png')
prev = Image.new('RGBA', (2048, 276 * 2), (35, 140, 190, 255))
lay = img.copy()
lay.putalpha(Image.fromarray((np.asarray(img)[..., 3] * 0.55).astype(np.uint8)))
for dx in (0, 1024):
    for dy in (0, 276):
        prev.alpha_composite(lay, (dx, dy))
prev.convert('RGB').save('预览_平铺.png')
print('ok', img.size)
