# -*- coding: utf-8 -*-
"""品红残留：每 5 帧扫，反预乘后 alpha>0.1 且 min(R,B)-G>40 的像素数（最大帧）。用法: python residue.py <sbs.mp4>"""
import sys, cv2, numpy as np
c = cv2.VideoCapture(sys.argv[1]); i = 0; mx = (0, 0)
while True:
    ok, f = c.read()
    if not ok: break
    if i % 5 == 0:
        W = f.shape[1] // 2; al = f[:, W:, 1].astype(np.float32) / 255; col = f[:, :W].astype(np.float32) / np.maximum(al, 1e-3)[..., None]
        m = (al > 0.1) & (np.minimum(col[..., 0], col[..., 2]) - col[..., 1] > 40)
        if m.sum() > mx[0]: mx = (int(m.sum()), i)
    i += 1
print(f"magenta_px_max={mx[0]} @frame{mx[1]}")
