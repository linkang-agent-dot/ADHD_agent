# -*- coding: utf-8 -*-
"""入场片补充验收：①身体尺度波动＝首帧头部列带内的头顶 y 与脚底 y 之差（排除举炮/火光）②头部半透明占比排除开火窗口后的最大值。
用法: python entrance_qa.py <sbs.mp4> <fire_start> <fire_end>"""
import sys, cv2, numpy as np
src, fs, fe = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
c = cv2.VideoCapture(src); i = 0; hs = []; semi = []; semi_fire = []
while True:
    ok, f = c.read()
    if not ok: break
    W = f.shape[1] // 2; a = f[:, W:, 1].astype(np.int16)
    ys, xs = np.where(a > 128)
    if i == 0:
        t0 = ys.min(); cols = xs[ys < t0 + 40]; xl, xr = cols.min(), cols.max()   # 首帧头顶 40px 内的列＝头部列带
    sub = a[:, xl:xr + 1] > 128; yy = np.where(sub.any(1))[0]
    hs.append(ys.max() - yy.min())
    t, b = ys.min(), ys.max(); band = a[t:t + int(0.45 * (b - t)) + 1]
    s = ((band > 20) & (band < 235)).sum() / max(1, (band > 20).sum())
    (semi_fire if fs <= i <= fe else semi).append(s); i += 1
hs = np.array(hs)
print(f"body_height px min/max={hs.min()}/{hs.max()} var={(hs.max()-hs.min())/hs.max()*100:.1f}%  head_semi_max(非开火段)={max(semi)*100:.2f}%  开火段{fs}-{fe}最大={max(semi_fire)*100:.2f}%")
