# -*- coding: utf-8 -*-
r"""SBS 左半彩色区的「品红溢色」后处理：把紫 / 品红色相的半透明光效改成指定色相（默认银蓝）。

为什么有它（2026-10-14 艾琳娜至尊展示 SBS v10）：品红幕源片里的半透明光效（能量爆发、涟漪）会混入幕布色，
keyer 解混后仍偏紫。角色本身没有紫色时，直接按色相把紫区挪到蓝即可，不用重出视频。
用法: python x3_sbs_hue_fix.py <in_sbs.mp4> <out_sbs.mp4> [--from 128,165] [--to 105] [--sat 0.8]
  --from  OpenCV 色相区间（0-179；紫≈130-150，品红≈150-165）。☠先确认角色服装色相不在区间内（藏青长袍≈110-125）
  --to    目标色相（银蓝≈100-108）
  --alpha-max  只动半透明像素（10-14 实测：艾琳娜能量光色相 103-124 与藏青长袍 113-119 重叠，只能按透明度区分）
"""
import argparse, subprocess, sys
import cv2
import numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
FF = r"C:\x3-project\client\Tools\VideoTools\ffmpeg\ffmpeg.exe"
ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("dst")
ap.add_argument("--from", dest="rng", default="128,165"); ap.add_argument("--to", type=int, default=105); ap.add_argument("--sat", type=float, default=0.8)
ap.add_argument("--alpha-max", type=int, default=255, help="只改 alpha 低于此值的像素（半透明光效）；角色服装与光效同色相时用，如 210")
a = ap.parse_args(); lo, hi = [int(x) for x in a.rng.split(",")]
c = cv2.VideoCapture(a.src); fps = c.get(5) or 30; W = int(c.get(3)); H = int(c.get(4)); hw = W // 2
p = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
    "-vf", "format=yuv420p", "-an", "-c:v", "libx264", "-crf", "20", "-preset", "slower", "-profile:v", "high", "-level", "4.0", "-refs", "1",
    "-movflags", "+faststart", a.dst], stdin=subprocess.PIPE)
n = hit = 0
while True:
    ok, f = c.read()
    if not ok:
        break
    L = f[:, :hw]; hsv = cv2.cvtColor(L, cv2.COLOR_BGR2HSV)
    A = cv2.cvtColor(f[:, hw:], cv2.COLOR_BGR2GRAY)
    m = (hsv[..., 0] >= lo) & (hsv[..., 0] <= hi) & (hsv[..., 1] > 25) & (A < a.alpha_max)
    if m.any():
        hsv[..., 0][m] = a.to; hsv[..., 1][m] = (hsv[..., 1][m] * a.sat).astype(np.uint8)
        f[:, :hw] = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR); hit += 1
    p.stdin.write(f.tobytes()); n += 1
p.stdin.close(); p.wait(); print(f"{n} 帧，改色 {hit} 帧 → {a.dst}")
