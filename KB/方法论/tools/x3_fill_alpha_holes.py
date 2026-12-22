# -*- coding: utf-8 -*-
r"""透明主稿补洞：remove_background 把人物内部的高光皮肤 / 白发 / 白色布料抠成透明洞时，用原图把「不和画布外缘连通的透明区」补成不透明。

为什么有它（2026-10-15 艾琳娜至尊银发、星璃传说胸口高光被抠穿，派生英雄卡上出现破洞）。
用法: python x3_fill_alpha_holes.py <透明主稿.png> <原白底图.png> <输出.png> [--max-area 0.02]
  --max-area  单个洞面积上限（占全图比例），超过的视为真背景（如手臂与身体间的空隙）不补
"""
import argparse, sys
import numpy as np
import cv2
from PIL import Image
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ap = argparse.ArgumentParser(); ap.add_argument("alpha"); ap.add_argument("orig"); ap.add_argument("out")
ap.add_argument("--max-area", type=float, default=0.02); a = ap.parse_args()
im = np.array(Image.open(a.alpha).convert("RGBA")); org = np.array(Image.open(a.orig).convert("RGB").resize((im.shape[1], im.shape[0])))
A = im[..., 3]; H, W = A.shape
hole = (A < 128).astype(np.uint8)
n, lab, stats, _ = cv2.connectedComponentsWithStats(hole, connectivity=4)
filled = 0
for i in range(1, n):
    x, y, w, h, area = stats[i]
    if x == 0 or y == 0 or x + w >= W or y + h >= H:
        continue                       # 和外缘连通 = 真背景
    if area > a.max_area * H * W:
        continue
    m = lab == i
    im[m, :3] = org[m]; im[m, 3] = 255; filled += 1
Image.fromarray(im).save(a.out); print(f"补了 {filled} 个洞 → {a.out}")
