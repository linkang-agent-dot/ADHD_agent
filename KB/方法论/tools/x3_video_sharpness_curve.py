# -*- coding: utf-8 -*-
# 逐帧锐度（灰度 Laplacian 方差，统一缩到 720×1280）。用途：查接缝/过渡段有没有「突然糊一下」。
# 注意：数值随画面内容变（近景脸≈150，带星空烛台的中景≈350），只拿「同一画面前后」或「切点两侧」比，别跨景别比。
# 11-12 星璃案：seedance 生成的过渡段比锁定的源帧软一半（80–115 vs 150/400），是糊的真因，不是加速或码率。
# 用法: sharp_curve.py video out_t0 out_t1 [label_offset]  → 打印每帧 Laplacian 方差（灰度，720 宽）
import sys, subprocess, numpy as np
v, t0, t1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
off = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
W, H = 720, 1280
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t0), '-i', v, '-t', str(t1 - t0), '-vf', 'scale=%d:%d,format=gray' % (W, H),
                      '-f', 'rawvideo', '-'], capture_output=True).stdout
n = len(raw) // (W * H)
a = np.frombuffer(raw[:n * W * H], np.uint8).reshape(n, H, W).astype(np.float32)
res = []
for i in range(n):
    f = a[i]
    lap = -4 * f[1:-1, 1:-1] + f[:-2, 1:-1] + f[2:, 1:-1] + f[1:-1, :-2] + f[1:-1, 2:]
    res.append((t0 + i / 24.0 - off, float(lap.var())))
for t, s in res:
    print('%.3f %.1f' % (t, s))
