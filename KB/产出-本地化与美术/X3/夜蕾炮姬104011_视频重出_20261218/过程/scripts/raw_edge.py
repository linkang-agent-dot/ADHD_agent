# -*- coding: utf-8 -*-
"""源片碰边：按品红优势估 alpha>0.5，统计贴上/左/右/下 3px 的帧数。用法: python raw_edge.py <raw.mp4>"""
import sys, cv2, numpy as np
c = cv2.VideoCapture(sys.argv[1]); cnt = dict(top=0, left=0, right=0, bottom=0); n = 0; fr = {k: [] for k in cnt}
while True:
    ok, f = c.read()
    if not ok: break
    f = f.astype(np.int16); ex = np.minimum(f[..., 0], f[..., 2]) - f[..., 1]
    m = ex < 0.35 * 250
    for k, s in (("top", m[:3]), ("left", m[:, :3]), ("right", m[:, -3:]), ("bottom", m[-3:])):
        if s.sum() > 3: cnt[k] += 1; fr[k].append(n)
    n += 1
print(sys.argv[1].split('/')[-1], n, {k: (v, (fr[k][0], fr[k][-1]) if fr[k] else None) for k, v in cnt.items()})
