# -*- coding: utf-8 -*-
"""镜头推拉检测：每 10 帧用下半身（人物框下 45%）SIFT 对首帧求相似变换的缩放。用法: python scale_track.py <sbs.mp4>"""
import sys, cv2, numpy as np
c = cv2.VideoCapture(sys.argv[1]); n = int(c.get(7)); sift = cv2.SIFT_create(3000); bf = cv2.BFMatcher(); sc = []
def feat(f):
    W = f.shape[1] // 2; a = f[:, W:, 1]; ys, _ = np.where(a > 128); t, b = ys.min(), ys.max()
    m = np.zeros(a.shape, np.uint8); m[int(b - 0.45 * (b - t)):b + 1] = 255; m &= (a > 128).astype(np.uint8) * 255
    return sift.detectAndCompute(cv2.cvtColor(f[:, :W], cv2.COLOR_BGR2GRAY), m)
c.set(1, 0); ok, f0 = c.read(); k0, d0 = feat(f0)
for i in range(10, n, 10):
    c.set(1, i); ok, f = c.read(); k, d = feat(f)
    g = [m for m, q in bf.knnMatch(d, d0, k=2) if m.distance < 0.7 * q.distance]
    A, _ = cv2.estimateAffinePartial2D(np.float32([k[m.queryIdx].pt for m in g]), np.float32([k0[m.trainIdx].pt for m in g]))
    sc.append(float(np.hypot(A[0, 0], A[0, 1])))
sc = np.array(sc); print(f"lower-body scale vs f0: min={sc.min():.3f} max={sc.max():.3f} 波动={(sc.max()-sc.min())*100:.1f}%")
