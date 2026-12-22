# 黑金皮肤礼包 两张结构稿（图#1）：只定布局/文字/主体位置，视觉在 reskin 时全部擦掉
import os
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__))
KB = os.path.dirname(H)
SCENE = os.path.join(KB, '手办场景_关键帧_v1', 'Honey_figurine_blackgold_scene.png')
F = lambda s: ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc', s)
def box(d, xy, fill, outline=(212, 175, 90), w=4, r=18):
    d.rounded_rectangle(xy, r, fill=fill, outline=outline, width=w)
def txt(d, xy, s, size, fill=(240, 210, 140), anchor='la'):
    d.text(xy, s, font=F(size), fill=fill, anchor=anchor)
def paste_fit(im, src, box_xy):
    x0, y0, x1, y1 = box_xy; s = Image.open(src).convert('RGB')
    w, h = x1 - x0, y1 - y0; k = max(w / s.width, h / s.height)
    s = s.resize((int(s.width * k), int(s.height * k)), Image.LANCZOS)
    l, t = (s.width - w) // 2, (s.height - h) // 2
    im.paste(s.crop((l, t, l + w, t + h)), (x0, y0))
def items(d, x, y, sz, gap, labels):
    for i, (a, b) in enumerate(labels):
        X = x + i * (sz + gap); box(d, (X, y, X + sz, y + sz), (60, 50, 40)); txt(d, (X + sz // 2, y + sz // 2), a, 30, anchor='mm')
        txt(d, (X + sz // 2, y + sz + 14), b, 26, fill=(255, 255, 255), anchor='ma')

# 页签版 1080x1920
im = Image.new('RGB', (1080, 1920), (20, 20, 24)); d = ImageDraw.Draw(im)
paste_fit(im, SCENE, (0, 0, 1080, 1920))
box(d, (0, 0, 1080, 110), (40, 30, 20), w=0, r=0); txt(d, (40, 30), '黑五狂欢', 46)
txt(d, (40, 150), '黑金至尊特惠礼包', 64)
box(d, (40, 245, 330, 305), (30, 25, 20), r=30); txt(d, (70, 255), '6D 23:59:59', 36)
box(d, (40, 330, 170, 390), (200, 160, 70), r=10); txt(d, (105, 360), '染色', 34, fill=(20, 20, 20), anchor='mm')
box(d, (820, 900, 1040, 990), (30, 25, 20), r=40); txt(d, (930, 945), '预览皮肤', 36, anchor='mm')
box(d, (30, 1290, 1050, 1700), (15, 12, 10), w=4)
txt(d, (540, 1320), '额外加赠', 44, anchor='ma')
items(d, 150, 1400, 170, 120, [('鉴赏证', '黑金鉴赏证'), ('宝箱', '藏品宝箱×N'), ('资源', '养成资源×N')])
txt(d, (540, 1640), '剩余购买次数：1', 30, fill=(230, 230, 230), anchor='ma')
box(d, (330, 1720, 750, 1820), (210, 170, 60), r=20); txt(d, (540, 1770), '$49.99', 54, fill=(30, 20, 10), anchor='mm')
box(d, (0, 1830, 1080, 1920), (60, 40, 25), w=0, r=0)
for i, s in enumerate(['集卡册', '鉴赏家手册', '黑金礼包', '每日礼包', '累充']):
    txt(d, (108 + i * 216, 1875), s, 28, fill=(255, 230, 170) if s == '黑金礼包' else (200, 180, 140), anchor='mm')
im.save(os.path.join(H, '结构稿_页签版.png'))

# 弹窗版：1080x1920 画布，中间 1020x1340 弹窗，背景是压暗的主城
im = Image.new('RGB', (1080, 1920), (55, 60, 50)); d = ImageDraw.Draw(im)
X0, Y0 = 30, 290; X1, Y1 = 1050, 1630
box(d, (X0, Y0, X1, Y1), (25, 22, 20), w=6, r=24)
txt(d, (X0 + 40, Y0 + 40), '黑金至尊特惠礼包', 58)
box(d, (X0 + 40, Y0 + 125, X0 + 330, Y0 + 180), (40, 30, 25), r=28); txt(d, (X0 + 70, Y0 + 132), '6D 23:59:59', 34)
d.ellipse((X1 - 90, Y0 + 25, X1 - 25, Y0 + 90), fill=(60, 45, 30), outline=(212, 175, 90), width=4); txt(d, (X1 - 57, Y0 + 57), '×', 40, anchor='mm')
VX0, VY0 = X0 + 30, Y0 + 210; VX1, VY1 = VX0 + 560, Y1 - 30
paste_fit(im, SCENE, (VX0, VY0, VX1, VY1)); d.rectangle((VX0, VY0, VX1, VY1), outline=(212, 175, 90), width=4)
box(d, (VX0 + 15, VY0 + 15, VX0 + 135, VY0 + 70), (200, 160, 70), r=10); txt(d, (VX0 + 75, VY0 + 43), '染色', 32, fill=(20, 20, 20), anchor='mm')
box(d, (VX0 + 160, VY1 - 100, VX1 - 160, VY1 - 25), (30, 25, 20), r=36); txt(d, ((VX0 + VX1) // 2, VY1 - 62), '预览皮肤', 32, anchor='mm')
RX = VX1 + 30
txt(d, (RX, VY0 + 10), '黑金染色皮肤', 40); txt(d, (RX, VY0 + 62), '拉拉队长·哈妮', 34, fill=(255, 255, 255))
txt(d, (RX, VY0 + 150), '额外加赠', 38)
for i, (a, b) in enumerate([('鉴赏证', '黑金鉴赏证'), ('宝箱', '藏品宝箱 ×N'), ('资源', '养成资源 ×N')]):
    Y = VY0 + 220 + i * 150; box(d, (RX, Y, RX + 120, Y + 120), (60, 50, 40)); txt(d, (RX + 60, Y + 60), a, 26, anchor='mm')
    txt(d, (RX + 140, Y + 42), b, 30, fill=(255, 255, 255))
txt(d, (RX + 175, VY1 - 190), '剩余购买次数：1', 26, fill=(230, 230, 230), anchor='ma')
box(d, (RX, VY1 - 140, X1 - 30, VY1 - 40), (210, 170, 60), r=20); txt(d, ((RX + X1 - 30) // 2, VY1 - 90), '$49.99', 50, fill=(30, 20, 10), anchor='mm')
im.save(os.path.join(H, '结构稿_弹窗版.png'))
print('ok')
