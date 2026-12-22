"""钓鱼 3749 主界面 · 场景安全区标尺图（1080x1920，底图 = v2.6 定稿）。给美术窗口重出整屏视频/海报用。
坐标 = 定稿 720x1280 实测 ×1.5，原点左上。用法：python -X utf8 build_safezone_20261111.py"""
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', '钓鱼优化_效果图_20261105', 'v2.6_20261110', 'out', 'v26_01_主界面待机_无批注.png')
F = lambda s: ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc', s)
im = Image.open(SRC).convert('RGBA').resize((1080, 1920), Image.LANCZOS)
ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
ZONES = [  # 名称, (x0,y0,x1,y1), 颜色
    ('顶部栏：标题/货币/排行入口 y0~220（人物头顶别进）', (0, 0, 1080, 220), (255, 60, 60)),
    ('右侧木板+按钮列 x≥905, y275~1575（竿梢/浮漂别进）', (905, 275, 1080, 1575), (255, 160, 0)),
    ('开始钓鱼 x305~755 y1575~1705', (305, 1575, 755, 1705), (0, 200, 255)),
    ('倍数钮 x772~852 y1600~1680', (772, 1600, 852, 1680), (0, 200, 255)),
    ('页签栏 y≥1720', (0, 1720, 1080, 1920), (255, 60, 60)),
]
for name, box, c in ZONES:
    d.rectangle(box, fill=c + (70,), outline=c + (255,), width=4)
LINES = [('人物帽顶 ≥ y270（定稿 277）', 270, (80, 255, 120)), ('船舷上沿 ≈ y1325', 1325, (255, 255, 0)), ('人物脚底 ≤ y1560', 1560, (80, 255, 120))]
for name, y, c in LINES:
    for x in range(0, 905, 28): d.line((x, y, x + 16, y), fill=c + (255,), width=4)
# 人物可用范围
d.rectangle((50, 270, 840, 1560), outline=(80, 255, 120, 255), width=3)
# 浮漂落点 / 鱼篓挂点
fx, fy = 830, 687
d.ellipse((fx - 16, fy - 16, fx + 16, fy + 16), outline=(255, 0, 255, 255), width=5); d.line((fx - 30, fy, fx + 30, fy), fill=(255, 0, 255, 255), width=3); d.line((fx, fy - 30, fx, fy + 30), fill=(255, 0, 255, 255), width=3)
bx, by = 615, 1545
d.rectangle((bx - 110, by - 290, bx + 110, by), outline=(255, 0, 255, 255), width=4)
d.ellipse((bx - 8, by - 8, bx + 8, by + 8), fill=(255, 0, 255, 255))
im.alpha_composite(ov)
d = ImageDraw.Draw(im)
def lab(xy, s, c=(255, 255, 255), size=24):
    x, y = xy; w = d.textlength(s, font=F(size))
    d.rectangle((x - 4, y - 2, x + w + 4, y + size + 8), fill=(0, 0, 0, 190)); d.text((x, y), s, font=F(size), fill=c)
lab((300, 150), ZONES[0][0], (255, 150, 150), 20); lab((470, 1000), '右侧木板+按钮列', (255, 200, 90)); lab((470, 1036), 'x≥905, y275~1575（竿梢/浮漂别进）', (255, 200, 90))
lab((12, 1728), ZONES[4][0], (255, 150, 150)); lab((60, 1712 - 110), ZONES[2][0], (120, 220, 255), 20)
for name, y, c in LINES: lab((12, y - 40 if y != 1325 else y + 8), name, c, 22)
lab((56, 276), '人物可用范围 x50~840（含竿身）', (120, 255, 150), 20)
lab((560, 610), '浮漂落点 (830, 687)', (255, 140, 255), 22)
lab((400, 1210), '鱼篓 = 单独透明 PNG 220x290', (255, 140, 255), 22); lab((400, 1246), '挂点 Anima/SceneBasket，底边中心 (615,1545)', (255, 140, 255), 20)
# 标尺
for y in range(0, 1920, 100):
    d.line((0, y, 22, y), fill=(255, 255, 255), width=2); d.text((26, y - 9), str(y), font=F(15), fill=(255, 255, 255))
for x in range(100, 1080, 100):
    d.line((x, 1898, x, 1920), fill=(255, 255, 255), width=2); d.text((x + 3, 1896), str(x), font=F(15), fill=(255, 255, 255))
out = os.path.join(HERE, '钓鱼主界面_场景安全区标尺_1080x1920_20261111.png')
im.convert('RGB').save(out); print(out)
