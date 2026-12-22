"""「旧 vs 新」小尺寸对比图：把 render_fixed.py --aa 0 出的 160px 无抗锯齿小图 1:1（不缩放、不平滑）贴到家园实机截图的地板上，
左→右：Role_Gem（现役正式美术，基准）/ 旧 kr 黑天鹅 / 新 kr2 简化版；上=紫色万圣地板，下=木地板；再出一张 3 倍最近邻放大版方便看像素。
python mk_compare_100px.py <render_dir> <purple_floor.png> <wood_floor.png> <out.png>"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
rd, purple, wood, out = sys.argv[1:5]
items = [('gem_00.png', 'Role_Gem（现役·基准）'), ('old_00.png', '旧 kr 黑天鹅 16.6k面'), ('new_00.png', '新 kr2 简化 3.2k面')]
font = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 13)
def panel(src, box):
    bg = Image.open(src).convert('RGBA').crop(box); d = ImageDraw.Draw(bg)
    for i, (f, lab) in enumerate(items):
        im = Image.open(os.path.join(rd, f)).convert('RGBA'); x = 20 + i * 165; y = 10
        bg.alpha_composite(im, (x, y))
        d.text((x + 6, y + 150), lab, fill=(255, 255, 255), font=font, stroke_width=2, stroke_fill=(0, 0, 0))
    return bg
p1 = panel(purple, (300, 1300, 820, 1480)); p2 = panel(wood, (420, 1350, 940, 1530))  # 选空地板区域，不和家具重叠
sh = Image.new('RGBA', (p1.width, p1.height + p2.height + 4), (40, 40, 40, 255)); sh.alpha_composite(p1, (0, 0)); sh.alpha_composite(p2, (0, p1.height + 4))
sh = sh.convert('RGB'); sh.save(out)
big = sh.resize((sh.width * 3, sh.height * 3), Image.NEAREST); big.save(out.replace('.png', '_放大3倍.png'))
print('COMPARE', out, sh.size)
