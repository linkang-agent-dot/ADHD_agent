# -*- coding: utf-8 -*-
"""动态卡面目检条：抽 0/18/36/54/71 帧横拼（每帧 340x512）+ 每帧脸部放大，存 <输出>.jpg。
用法：python -X utf8 video_strip.py <视频.mp4> <输出.jpg> [--face x0 y0 x1 y1]（680x1024 坐标）
"""
import sys, argparse
import cv2
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser(); ap.add_argument("v"); ap.add_argument("out"); ap.add_argument("--face", nargs=4, type=int)
a = ap.parse_args()
cap = cv2.VideoCapture(a.v); fr = []
while True:
    ok, f = cap.read()
    if not ok:
        break
    fr.append(Image.fromarray(f[..., ::-1]))
idx = [0, 18, 36, 54, len(fr) - 1]
rows = 2 if a.face else 1
s = Image.new("RGB", (340 * len(idx), 512 * rows), (0, 0, 0))
for k, i in enumerate(idx):
    s.paste(fr[i].resize((340, 512)), (k * 340, 0))
    if a.face:
        s.paste(fr[i].crop(tuple(a.face)).resize((340, 512)), (k * 340, 512))
s.save(a.out, quality=88)
print(len(fr), "frames ->", a.out)
