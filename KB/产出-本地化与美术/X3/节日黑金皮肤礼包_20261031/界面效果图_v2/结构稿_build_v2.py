# 页签版 v2 结构稿：额外加赠缩成左侧竖条（视频左边空档），底部只留购买次数+价格，视频不被遮挡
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
im = Image.new('RGB', (1080, 1920), (20, 20, 24)); d = ImageDraw.Draw(im)
paste_fit(im, SCENE, (0, 0, 1080, 1920))
box(d, (0, 0, 1080, 110), (40, 30, 20), w=0, r=0); txt(d, (40, 30), '黑五狂欢', 46)
txt(d, (40, 150), '黑金至尊特惠礼包', 64)
box(d, (40, 245, 330, 305), (30, 25, 20), r=30); txt(d, (70, 255), '6D 23:59:59', 36)
box(d, (40, 330, 170, 390), (200, 160, 70), r=10); txt(d, (105, 360), '染色', 34, fill=(20, 20, 20), anchor='mm')
box(d, (820, 900, 1040, 990), (30, 25, 20), r=40); txt(d, (930, 945), '预览皮肤', 36, anchor='mm')
# 左侧竖排加赠条：x 30~200，y 900~1500，三格竖排
box(d, (30, 900, 200, 1500), (15, 12, 10), w=3, r=16)
txt(d, (115, 920), '额外加赠', 28, anchor='ma')
for i, (a, b) in enumerate([('鉴赏证', '黑金鉴赏证'), ('宝箱', '宝箱×N'), ('资源', '养成×N')]):
    Y = 975 + i * 172
    box(d, (55, Y, 175, Y + 120), (60, 50, 40), w=3, r=12); txt(d, (115, Y + 60), a, 24, anchor='mm')
    txt(d, (115, Y + 128), b, 22, fill=(255, 255, 255), anchor='ma')
# 底部：只留购买次数 + 价格按钮（不再有大面板）
txt(d, (540, 1660), '剩余购买次数：1', 30, fill=(240, 240, 240), anchor='ma')
box(d, (330, 1710, 750, 1810), (210, 170, 60), r=20); txt(d, (540, 1760), '$49.99', 54, fill=(30, 20, 10), anchor='mm')
box(d, (0, 1830, 1080, 1920), (60, 40, 25), w=0, r=0)
for i, s in enumerate(['集卡册', '鉴赏家手册', '黑金礼包', '每日礼包', '累充']):
    txt(d, (108 + i * 216, 1875), s, 28, fill=(255, 230, 170) if s == '黑金礼包' else (200, 180, 140), anchor='mm')
im.save(os.path.join(H, '结构稿_页签版_v2.png'))
print('ok')
