# -*- coding: utf-8 -*-
"""头部区放大检查：取最差头部半透明帧 + 0%/50%，裁头部区原尺寸，深底/浅底合成+alpha 并排。用法: python headzoom.py <sbs.mp4> <out.jpg> [帧号...]"""
import sys, cv2, numpy as np
src, out = sys.argv[1], sys.argv[2]
c = cv2.VideoCapture(src); n = int(c.get(7))
idx = [int(x) for x in sys.argv[3:]] or [0, n // 2, n - 1]
rows = []
for i in idx:
    c.set(1, min(i, n - 1)); ok, f = c.read(); H, W2 = f.shape[:2]; W = W2 // 2
    a = f[:, W:, 1]; ys, xs = np.where(a > 128); t, b = ys.min(), ys.max(); hb = t + int(0.45 * (b - t))
    x0, x1 = max(0, xs.min() - 10), min(W, xs.max() + 10)
    col = f[t:hb, x0:x1, :W].astype(np.float32) if False else f[t:hb, x0:x1].astype(np.float32)
    al = f[t:hb, W + x0:W + x1, 1:2].astype(np.float32) / 255
    dark = np.clip(col + (1 - al) * np.array([45, 30, 25]), 0, 255).astype(np.uint8)
    light = np.clip(col + (1 - al) * np.array([235, 235, 235]), 0, 255).astype(np.uint8)
    row = np.hstack([dark, light, f[t:hb, W + x0:W + x1]])
    cv2.putText(row, f"f{i}", (6, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
    rows.append(row)
w = max(r.shape[1] for r in rows)
rows = [np.pad(r, ((0, 0), (0, w - r.shape[1]), (0, 0))) for r in rows]
cv2.imencode(".jpg", np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 90])[1].tofile(out)
