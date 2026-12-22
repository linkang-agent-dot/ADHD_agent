# -*- coding: utf-8 -*-
"""SBS 循环接缝：尾部 N 帧逐帧向首帧溶解（两半同权重，预乘色与 alpha 一致），末帧停在 N/(N+1) 处避免与首帧重复。
用法: python _loopfix.py <in_sbs> <out_sbs> [N]"""
import subprocess, sys
import cv2
import numpy as np

src, dst = sys.argv[1], sys.argv[2]
N = int(sys.argv[3]) if len(sys.argv) > 3 else 15
FF = r"C:\x3-project\client\Tools\VideoTools\ffmpeg\ffmpeg.exe"
c = cv2.VideoCapture(src); fr = []
while True:
    ok, f = c.read()
    if not ok:
        break
    fr.append(f)
h, w, _ = fr[0].shape
f0 = fr[0].astype(np.float32); n = len(fr)
for k in range(N):
    i = n - N + k
    t = (k + 1) / (N + 1)
    fr[i] = np.clip(fr[i].astype(np.float32) * (1 - t) + f0 * t, 0, 255).astype(np.uint8)
p = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", "30", "-i", "-",
                      "-an", "-c:v", "libx264", "-profile:v", "high", "-level", "4.0", "-refs", "1", "-pix_fmt", "yuv420p",
                      "-crf", "20", "-movflags", "+faststart", dst], stdin=subprocess.PIPE)
for f in fr:
    p.stdin.write(f.tobytes())
p.stdin.close(); p.wait()
print("frames", n, "dissolve", N)
