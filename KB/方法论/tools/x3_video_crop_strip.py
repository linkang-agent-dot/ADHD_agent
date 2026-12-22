# -*- coding: utf-8 -*-
# 按固定步长从视频抽帧、裁同一块区域、打时间标签、拼成一张条图。用途：逐帧看嘴型（对台词）、看男主有没有露脸、看接缝跳变。
# 第 11 个参数=label_offset，标签会额外显示「片+offset」的成片时间。
# 用法: lipstrip.py video t0 t1 step x y w h cols out.png [label_offset]
import sys, subprocess, io, os
from PIL import Image, ImageDraw, ImageFont
v, t0, t1, step, x, y, w, h, cols, out = sys.argv[1:11]
off = float(sys.argv[11]) if len(sys.argv) > 11 else 0.0
t0, t1, step = float(t0), float(t1), float(step)
x, y, w, h, cols = int(x), int(y), int(w), int(h), int(cols)
font = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 22)
tiles = []
t = t0
while t <= t1 + 1e-6:
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '%.3f' % t, '-i', v, '-frames:v', '1',
                          '-vf', 'crop=%d:%d:%d:%d' % (w, h, x, y), '-f', 'image2pipe', '-vcodec', 'png', '-'],
                         capture_output=True).stdout
    im = Image.open(io.BytesIO(raw)).convert('RGB')
    d = ImageDraw.Draw(im)
    lab = '%.2f' % t if off == 0 else '%.2f (片%.2f)' % (t, t + off)
    d.rectangle([0, 0, len(lab) * 12 + 8, 28], fill=(0, 0, 0))
    d.text((4, 2), lab, fill=(255, 255, 0), font=font)
    tiles.append(im)
    t += step
rows = (len(tiles) + cols - 1) // cols
sheet = Image.new('RGB', (cols * w, rows * h), (30, 30, 30))
for i, im in enumerate(tiles):
    sheet.paste(im, ((i % cols) * w, (i // cols) * h))
sheet.save(out)
print(out, len(tiles))
