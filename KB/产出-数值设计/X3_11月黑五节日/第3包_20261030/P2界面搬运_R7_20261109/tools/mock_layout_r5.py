# -*- coding: utf-8 -*-
"""星辰命运轮主界面布局示意合成（11-10 用户反馈：按钮立台面 / 删牌匾 / 套装图标避让）。
底图 = 本地服实机截图 11_main_final.png（1080x1920）。只做示意，不代替实机截图验收。
用法: python mock_layout_r5.py <out.png> [--spin-cy 1438] [--spin-scale 0.82] [--jump-dy 0] [--shell <去牌匾外壳png>]
补背景：台面/牌匾内腔横向均匀 ⇒ 逐行线性插值；立柱用左右对称镜像；不用 inpaint（大块会糊）。
"""
import argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SHOT = 'D:/X3SlotR7c_20261110/shots/11_main_final.png'
FONT = 'C:/x3-project/client/Assets/Res/UI/Font/P2Noto.ttf'
ICON = 'C:/x3-project/client/Assets/Res/UI/Spirits/HeroSupremeSet/img_hero_supremeset_icon_skin_celeste.png'
# 外壳在屏幕上的位置（SlotPanel 上移 35 后 MachineShell 1030x857 居中于 y=960-(-208+35)=1133）
SHELL_BOX = (25, 1133 - 428, 25 + 1030, 1133 - 428 + 857)

ap = argparse.ArgumentParser()
ap.add_argument('out')
ap.add_argument('--spin-cy', type=float, default=1438)
ap.add_argument('--spin-scale', type=float, default=0.82)
ap.add_argument('--jump-dy', type=int, default=0, help='跳过动画整组上移像素（正数=上移）')
ap.add_argument('--jump-dx', type=int, default=0, help='跳过动画整组水平位移（负数=左移）')
ap.add_argument('--jump-beside', type=int, nargs=2, metavar=('CX', 'CY'),
                help='跳过动画改放到台面上（按钮旁）：擦原位，按原样式重画文字 + 贴勾选框，中心在 (CX, CY)')
ap.add_argument('--shell', help='去牌匾后的外壳 png（原尺寸 1238x1166 RGBA）')
ap.add_argument('--bet-scale', type=float, default=0.9)
ap.add_argument('--bet-top', type=float, help='倍数圆钮顶边对齐到该屏幕 y（不给则中心在 1432）')
ap.add_argument('--label-follow', action='store_true', help='「消耗倍数」跟随圆钮放到其正下方（按原样式重绘）')
a = ap.parse_args()

src = Image.open(SHOT).convert('RGBA')
A = np.array(src).astype(float)


def hfill(box):
    x0, y0, x1, y1 = box
    t = np.linspace(0, 1, x1 - x0)[:, None]
    for y in range(y0, y1):
        A[y, x0:x1] = A[y, x0 - 1] * (1 - t) + A[y, x1] * t


def tile(box, cx):
    x0, y0, x1, y1 = box
    A[y0:y1, x0:x1] = A[y0:y1, cx:cx + 1]


def mirror(box):
    x0, y0, x1, y1 = box
    A[y0:y1, x0:x1] = A[y0:y1, 1080 - x1:1080 - x0][:, ::-1]


def cut(box, shape):
    p = src.crop(box)
    m = Image.new('L', p.size, 0)
    d = ImageDraw.Draw(m)
    w, h = p.size
    if shape == 'e':
        d.ellipse((2, 2, w - 3, h - 3), fill=255)
    elif shape == 'r':
        d.rounded_rectangle((7, 7, w - 8, h - 8), radius=12, fill=255)
    else:  # 整组搬运：边缘羽化，避免搬出方框接缝
        from PIL import ImageFilter
        d.rectangle((8, 8, w - 9, h - 9), fill=255)
        m = m.filter(ImageFilter.GaussianBlur(4))
    p.putalpha(m)
    return p


spin = cut((344, 1404, 692, 1504), 'r')
bet = cut((811, 1386, 947, 1497), 'e')
jump = cut((440, 1338, 664, 1400), 'x')
# 删牌匾内容
tile((262, 778, 818, 872), 335)
mirror((746, 770, 886, 896))
# 台面：旧按钮区
hfill((342, 1402, 696, 1508))
mirror((807, 1380, 951, 1502))
for y in range(1380, 1502):
    for i, x in enumerate(range(807, 821)):
        k = (i + 1) / 15
        A[y, x] = A[y, 806] * (1 - k) + A[y, x] * k
if a.jump_dy or a.jump_dx or a.jump_beside:
    hfill((440, 1338, 664, 1400))
# 套装：切换钮被法杖头压住的一角 + 旧图标区
tile((62, 604, 172, 629), 205)
hfill((56, 629, 206, 778))
im = Image.fromarray(A.clip(0, 255).astype(np.uint8), 'RGBA')

if a.shell:
    # 用去牌匾外壳替换外壳上半部（只换牌匾所在高度带，下方实机内容不动）
    shell = Image.open(a.shell).convert('RGBA').resize((SHELL_BOX[2] - SHELL_BOX[0], SHELL_BOX[3] - SHELL_BOX[1]), Image.LANCZOS)
    band_h = int(300 * (SHELL_BOX[3] - SHELL_BOX[1]) / 1166)  # 原图 y<300 ⇒ 牌匾+横梁
    orig_band = src.crop((SHELL_BOX[0], SHELL_BOX[1], SHELL_BOX[2], SHELL_BOX[1] + band_h))
    # 先把原牌匾区域还原成外壳背后的背景：用外壳上方同列像素逐列向下延伸（背景是暗色星空/角色）
    B = np.array(im).astype(float)
    x0, y0 = SHELL_BOX[0], SHELL_BOX[1]
    for x in range(x0, SHELL_BOX[2]):
        B[y0:y0 + band_h, x] = B[y0 - 1, x]
    im = Image.fromarray(B.clip(0, 255).astype(np.uint8), 'RGBA')
    im.alpha_composite(shell.crop((0, 0, shell.width, band_h)), (x0, y0))


def paste(p, center, scale=1.0):
    p = p.resize((int(p.width * scale), int(p.height * scale)), Image.LANCZOS)
    im.alpha_composite(p, (int(center[0] - p.width / 2), int(center[1] - p.height / 2)))


if a.jump_beside:
    cx, cy = a.jump_beside
    box = src.crop((603, 1342, 657, 1396))          # 勾选框（棕色方块）单独裁
    bm = Image.new('L', box.size, 0)
    ImageDraw.Draw(bm).rounded_rectangle((1, 1, box.width - 2, box.height - 2), radius=5, fill=255)
    box.putalpha(bm)
    f = ImageFont.truetype(FONT, 34)
    tw = ImageDraw.Draw(im).textlength('跳过动画', font=f)
    left = int(cx - (tw + 8 + box.width) / 2)
    ImageDraw.Draw(im).text((left, cy), '跳过动画', font=f, fill=(238, 184, 104, 255),
                            stroke_width=2, stroke_fill=(40, 26, 12, 255), anchor='lm')
    im.alpha_composite(box, (int(left + tw + 8), int(cy - box.height / 2)))
elif a.jump_dy or a.jump_dx:
    im.alpha_composite(jump, (440 + a.jump_dx, 1338 - a.jump_dy))
paste(spin, (518, a.spin_cy), a.spin_scale)
bet_h = bet.height * a.bet_scale
bet_cy = a.bet_top + bet_h / 2 if a.bet_top is not None else 1432
paste(bet, (845, bet_cy), a.bet_scale)
if a.label_follow:
    # 擦原「消耗倍数」（金色前沿上），在圆钮正下方按原样式重绘
    B = np.array(im).astype(float)
    t = np.linspace(0, 1, 130)[:, None]
    for y in range(1508, 1548):
        B[y, 815:945] = B[y, 814] * (1 - t) + B[y, 945] * t
    im = Image.fromarray(B.clip(0, 255).astype(np.uint8), 'RGBA')
    lf, lxy = ImageFont.truetype(FONT, 28), (845, bet_cy + bet_h / 2 + 18)
    ImageDraw.Draw(im).text(lxy, '消耗倍数', font=lf, fill=(30, 20, 10, 255), stroke_width=5, stroke_fill=(30, 20, 10, 255), anchor='mm')
    ImageDraw.Draw(im).text(lxy, '消耗倍数', font=lf, fill=(255, 255, 255, 255), stroke_width=1, stroke_fill=(255, 255, 255, 255), anchor='mm')
icon = Image.open(ICON).convert('RGBA').resize((150, 150), Image.LANCZOS)
im.alpha_composite(icon, (52, 636))
ImageDraw.Draw(im).text((127, 778), '套装', font=ImageFont.truetype(FONT, 30), fill=(255, 236, 196, 255),
                        stroke_width=3, stroke_fill=(40, 22, 8, 255), anchor='mm')
im.convert('RGB').save(a.out)
print('ok', a.out)
