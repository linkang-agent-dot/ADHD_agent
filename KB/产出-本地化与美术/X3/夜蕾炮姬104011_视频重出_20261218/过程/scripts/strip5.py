# -*- coding: utf-8 -*-
"""SBS 5 点抽帧并排图（0/25/50/75/100%）：每行 左彩 / 右 alpha / 深底合成 / 浅底合成。用法: python strip5.py <sbs.mp4> <out.jpg> [行高]"""
import sys, cv2, numpy as np
src, out = sys.argv[1], sys.argv[2]; RH = int(sys.argv[3]) if len(sys.argv) > 3 else 400
c = cv2.VideoCapture(src); n = int(c.get(7)); rows = []
for t in (0, .25, .5, .75, 1):
    c.set(1, min(n - 1, int(round(t * (n - 1))))); ok, f = c.read()
    H, W2 = f.shape[:2]; W = W2 // 2
    col = f[:, :W].astype(np.float32); al = f[:, W:, 1:2].astype(np.float32) / 255
    dark = col + (1 - al) * np.array([45, 30, 25], np.float32)
    light = col + (1 - al) * np.array([235, 235, 235], np.float32)
    row = np.hstack([f[:, :W], f[:, W:], np.clip(dark, 0, 255).astype(np.uint8), np.clip(light, 0, 255).astype(np.uint8)])
    s = RH / H; row = cv2.resize(row, (int(row.shape[1] * s), RH), interpolation=cv2.INTER_AREA)
    cv2.putText(row, f"{int(t*100)}%", (8, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2)
    rows.append(row)
cv2.imencode(".jpg", np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])[1].tofile(out)
