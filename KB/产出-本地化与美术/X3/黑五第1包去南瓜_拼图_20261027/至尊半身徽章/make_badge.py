# 至尊「高级皮肤」半身徽章：从 Role_F_<hero>_SkinXX.png（1024x1536 透明全身立绘）裁头顶→大腿上部的正方形，缩 256x256。
# 用法: python make_badge.py <fullbody.png> <out.png> [--h 0.50] [--top 26] [--cx auto|<像素>]
import sys, argparse
from PIL import Image
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out')
ap.add_argument('--h', type=float, default=0.50, help='裁切高度 = 人物高度 x h')
ap.add_argument('--top', type=int, default=26, help='成品里头顶离上边的像素（256 尺度）')
ap.add_argument('--headtop', type=int, default=None, help='手动指定原图头顶 y（有弓/头饰冲高时用）')
ap.add_argument('--cx', default='auto')
a = ap.parse_args()
im = Image.open(a.src).convert('RGBA'); al = im.split()[3]
x0, y0, x1, y1 = al.getbbox(); H = y1 - y0
side = int(H * a.h)
head = a.headtop if a.headtop is not None else y0
scale = 256 / side
top = int(head - a.top / scale)
if a.cx == 'auto':
    band = al.crop((0, head, im.width, head + side)).point(lambda v: 255 if v > 128 else 0)
    xs = [x for x in range(band.width) if band.crop((x, 0, x + 1, band.height)).getbbox()]
    # 用上半段（躯干）的质心定中，避开弓 / 法杖这类伸出去的道具
    hist = [sum(1 for v in band.crop((x, 0, x + 1, band.height)).getdata() if v) for x in range(band.width)]
    tot = sum(hist); cx = int(sum(i * v for i, v in enumerate(hist)) / tot)
else:
    cx = int(a.cx)
left = cx - side // 2
canvas = Image.new('RGBA', (side, side), (0, 0, 0, 0))
canvas.alpha_composite(im.crop((max(left, 0), max(top, 0), min(left + side, im.width), min(top + side, im.height))), (max(-left, 0), max(-top, 0)))
canvas.resize((256, 256), Image.LANCZOS).save(a.out)
print('bbox', (x0, y0, x1, y1), 'side', side, 'crop', (left, top), 'cx', cx)
