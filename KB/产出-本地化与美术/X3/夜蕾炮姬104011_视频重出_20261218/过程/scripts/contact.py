# -*- coding: utf-8 -*-
"""源片联系表：均匀抽 N 帧拼一行（或两行）。用法: python contact.py <video> <out.jpg> [N=10] [行高=420]"""
import sys, cv2, numpy as np
src, out = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 10; RH = int(sys.argv[4]) if len(sys.argv) > 4 else 420
c = cv2.VideoCapture(src); n = int(c.get(7)); ims = []
for k in range(N):
    i = int(round(k * (n - 1) / (N - 1))); c.set(1, i); ok, f = c.read()
    f = cv2.resize(f, (int(f.shape[1] * RH / f.shape[0]), RH), interpolation=cv2.INTER_AREA)
    cv2.putText(f, str(i), (5, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2); ims.append(f)
h = (N + 1) // 2
row1, row2 = np.hstack(ims[:h]), np.hstack(ims[h:] + [np.zeros_like(ims[0])] * (h - (N - h)))
cv2.imencode(".jpg", np.vstack([row1, row2]), [cv2.IMWRITE_JPEG_QUALITY, 85])[1].tofile(out)
