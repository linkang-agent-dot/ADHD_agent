# -*- coding: utf-8 -*-
"""礼包图 v3：AI 门头场景 + 超采样矢量飘带（中段 y≈170~244 包住 PackName 文本框 x65-306/y166-246）。"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

H = r'C:\Users\linkang\AppData\Local\Temp\claude\C--Users-linkang\5d9ac2b9-c94a-4788-ab6b-8e0f1ef1f4a7\scratchpad\hwdoor' + '\\'
K = 4
Wd, Ht = 368, 260

def arc_band(x0, x1, ytop, ybot, sag, n=80):
    """上下沿都是向下弯的弧（中间低两边高），返回多边形点（放大 K 倍）。"""
    top, bot = [], []
    for i in range(n + 1):
        t = i / n
        x = x0 + (x1 - x0) * t
        dy = -sag * (1 - (2 * t - 1) ** 2)  # 中间上拱
        top.append((x * K, (ytop + dy) * K))
        bot.append((x * K, (ybot + dy) * K))
    return top + bot[::-1]

def ribbon_layer():
    big = Image.new('RGBA', (Wd * K, Ht * K), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    EDGE = (240, 136, 34, 255)
    DARK = (58, 18, 82, 255)
    # 两端燕尾（在主带后面）
    for side in (0, 1):
        if side == 0:
            pts = [(8, 186), (52, 180), (52, 238), (8, 244), (26, 214)]
        else:
            pts = [(360, 186), (316, 180), (316, 238), (360, 244), (342, 214)]
        d.polygon([(x * K, y * K) for x, y in pts], fill=EDGE)
        inner = [(x + (3 if side == 0 else -3), y + (3 if i in (0, 1) else -3 if i in (2, 3) else 0)) for i, (x, y) in enumerate(pts)]
        d.polygon([(x * K, y * K) for x, y in inner], fill=DARK)
    # 折角阴影
    d.polygon([(40 * K, 236 * K), (56 * K, 246 * K), (56 * K, 230 * K)], fill=(30, 8, 45, 255))
    d.polygon([(328 * K, 236 * K), (312 * K, 246 * K), (312 * K, 230 * K)], fill=(30, 8, 45, 255))
    # 主带：橙边 + 紫色渐变
    d.polygon(arc_band(36, 332, 166, 248, 6), fill=EDGE)
    band_mask = Image.new('L', big.size, 0)
    ImageDraw.Draw(band_mask).polygon(arc_band(40, 328, 170, 244, 6), fill=255)
    grad = Image.new('RGBA', big.size)
    g = np.zeros((big.size[1], big.size[0], 4), dtype=np.uint8)
    for y in range(big.size[1]):
        t = min(max((y / K - 164) / 84, 0), 1)
        c0, c1 = np.array([150, 70, 200]), np.array([82, 26, 120])
        c = c0 + (c1 - c0) * t
        g[y, :, :3] = c
        g[y, :, 3] = 255
    grad = Image.fromarray(g, 'RGBA')
    big.paste(grad, (0, 0), band_mask)
    # 上沿高光
    hl = Image.new('L', big.size, 0)
    ImageDraw.Draw(hl).polygon(arc_band(42, 326, 171, 178, 6), fill=110)
    big.paste(Image.new('RGBA', big.size, (255, 210, 255, 255)), (0, 0), hl)
    return big.resize((Wd, Ht), Image.LANCZOS)

rib = ribbon_layer()
scene = Image.open(H + 'img_Activity_hw_visit_pack.png').convert('RGBA')
S = np.array(scene)
S[176:, :, 3] = 0  # 去掉 v1 自带细飘带及以下
scene2 = Image.fromarray(S, 'RGBA')
sh = Image.new('RGBA', (Wd, Ht), (0, 0, 0, 0))
sh.putalpha(scene2.split()[3].point(lambda v: 70 if v else 0))
canvas = Image.new('RGBA', (Wd, Ht), (0, 0, 0, 0))
canvas.alpha_composite(scene2, (0, 0))
canvas.alpha_composite(rib)
canvas.save(H + 'img_Activity_hw_visit_pack_v3.png')
print('bbox', canvas.getbbox())

pv = canvas.copy()
d = ImageDraw.Draw(pv)
f = ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc', 42)
txt = '南瓜糖果屋'
bb = d.textbbox((0, 0), txt, font=f)
tw, th = bb[2] - bb[0], bb[3] - bb[1]
d.text((65 + (241 - tw) // 2, 166 + (80 - th) // 2 - bb[1]), txt, font=f, fill=(255, 236, 150, 255), stroke_width=2, stroke_fill=(70, 30, 10, 255))
ref = Image.open(H + 'img_Activity_anniv_visit_pack.png').convert('RGBA')
cmp = Image.new('RGBA', (368 * 3 + 40, 260), (50, 50, 60, 255))
cmp.alpha_composite(ref, (0, 0)); cmp.alpha_composite(canvas, (388, 0)); cmp.alpha_composite(pv, (776, 0))
cmp.resize((cmp.width * 2, 520)).save(H + 'pack_v3_compare.png')
