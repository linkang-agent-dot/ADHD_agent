# -*- coding: utf-8 -*-
"""集卡册×纪念卡 球星卡化 效果图：真机帧打底，只换必需的部分；缺的标「待出」，不编数字。
用法：python -X utf8 make_mockups.py
"""
import os, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageEnhance, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(os.path.dirname(HERE), '效果图'); os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, r'C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\纪念卡表现优化_20261117\_tools')
import make_mockups as v1          # noqa
import make_mockups_v5 as v5       # noqa
F = lambda n, b=True: ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc' if b else r'C:\Windows\Fonts\msyh.ttc', n)
CB = r'C:\ADHD_agent\KB\产出-工具与可视化\X3黑五狂欢误直达集卡册_只读定位_20261114\实机验收_20261114\leader抽帧\t_15.png'
MC = r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\第3包_20261030\接手_20261105\Unity实机_20261109\纪念卡16语_cn.png'
CARD = r'C:\ADHD_agent\KB\产出-交互原型\X3_节日集卡册界面_20261026\美术_卡面v1\festival_card_c1_1.png'


def tag(d, xy, text, size=18, fill=(255, 80, 60)):
    x, y = xy; f = F(size); bb = d.textbbox((0, 0), text, font=f)
    d.rounded_rectangle([x - 6, y - 4, x + bb[2] - bb[0] + 6, y + bb[3] - bb[1] + 8], 6, fill=(20, 10, 6, 220), outline=fill, width=2)
    d.text((x, y), text, font=f, fill=fill)


def caption(img, title, sub):
    w = max(img.width, 980); out = Image.new('RGB', (w, img.height + 110), (18, 14, 10)); out.paste(img.convert('RGB'), ((w - img.width) // 2, 0))
    d = ImageDraw.Draw(out); d.text((16, img.height + 10), title, font=F(30), fill=(255, 215, 140)); d.text((16, img.height + 58), sub, font=F(20, False), fill=(220, 210, 190))
    return out


def m1():
    im = Image.open(CB).convert('RGBA').crop((0, 0, 604, 1114))
    d = ImageDraw.Draw(im)
    face = v1.load(v1.F1)
    # 第 1 章「丰收晚宴」章奖宝箱实测框 (156,634)-(204,675)：同位置同尺寸替换成纪念卡张数图标（图标待出，用卡面缩略占位）
    x0, y0, x1, y1 = 154, 631, 206, 677
    d.rounded_rectangle([x0, y0, x1, y1], 6, fill=(46, 28, 12, 255))
    th = face.resize((30, 44), Image.LANCZOS).convert('RGBA')
    im.alpha_composite(th, (x0 + 11, y0 + 1))
    d.rectangle([x0 + 11, y0 + 1, x0 + 41, y0 + 45], outline=(255, 215, 130), width=2)
    d.rectangle([x0 - 3, y0 - 3, x1 + 3, y1 + 3], outline=(255, 70, 50), width=3)
    tag(d, (x0 - 12, y0 - 34), '图标待出', 16)
    tag(d, (24, 690), '章奖 = 自选宝箱 + 本期纪念卡 N 张（N 待用户定）', 17)
    # 全收集奖励：说明加纪念卡（不加控件，只标注）
    tag(d, (150, 368), '全齐奖：保留铭牌+装饰物，再加纪念卡 N 张（待用户定）', 15)
    return caption(im, '① 卡册主界面：章奖 / 全齐奖 产出纪念卡张数', '底图=黑五节日册真实运行帧（11-14 实机验收 t_15）；只改了第 1 章章奖图标和两条标注')


def m2():
    im = Image.open(MC).convert('RGBA')
    W, H = im.size
    # 第一排第 2 张卡的位置（1080 宽：三列卡，每张约 x=388..688, y=355..760，按实测比例）
    x0, y0, x1, y1 = 388, 357, 692, 762
    c = v5.serial_card(v1.load(v1.F1), 'red', 'No.007', '', first=True, cw=x1 - x0)
    c = c.resize((x1 - x0, y1 - y0), Image.LANCZOS)
    g = v1.glow(c.convert('RGB'), (255, 70, 50), radius=22, pad=24)
    im.alpha_composite(g.convert('RGBA'), (x0 - 24, y0 - 24))
    d = ImageDraw.Draw(im)
    cx = (x0 + x1) // 2
    tag(d, (W - 640, 40), 'LV7 编号签名卡（编号/签名/首发标；正式框待出）', 26)
    d.line([(W - 330, 82), (cx, y0 - 30)], fill=(255, 80, 60), width=5)
    d.polygon([(cx - 14, y0 - 40), (cx + 14, y0 - 40), (cx, y0 - 22)], fill=(255, 80, 60))
    out = im.resize((540, 960), Image.LANCZOS)
    return caption(out, '② 纪念卡册列表：LV7 那张一眼能认出来', '底图=纪念卡册真实运行帧（11-09 Unity 实机 1080×1920）；只换了第一排中间一张')


def m3():
    card = Image.open(CARD).convert('RGBA')
    w, h = card.size
    band = Image.new('RGB', (w, h)); px = band.load()
    for y in range(h):
        for x in range(w):
            t = (x * 0.9 + y * 0.6) / 70.0
            px[x, y] = (int(128 + 127 * math.sin(t)), int(128 + 127 * math.sin(t + 2.1)), int(128 + 127 * math.sin(t + 4.2)))
    foil = ImageChops.screen(card.convert('RGB'), ImageEnhance.Brightness(band).enhance(0.32))
    foil = foil.convert('RGBA'); foil.putalpha(card.split()[3])
    gap = 40; out = Image.new('RGBA', (max(w * 2 + gap * 3, 980), h + 120), (24, 18, 12, 255))
    out.alpha_composite(card, (gap, 60)); out.alpha_composite(foil, (w + gap * 2, 60))
    d = ImageDraw.Draw(out)
    d.text((gap, 10), '普通版（现有卡面）', font=F(26), fill=(235, 225, 205))
    d.text((w + gap * 2, 10), '闪卡平行版（同图+折射）', font=F(26), fill=(255, 200, 120))
    tag(d, (gap, h + 70), '闪光为程序叠的占位，正式折射工艺待出（TA）', 24)
    return caption(out, '③ 闪卡平行版：同一张藏品，开包小概率开成闪版', '底图=节日册现有卡面 festival_card_c1_1；闪卡全套 → 纪念卡 LV7 的那一张')


if __name__ == '__main__':
    for fn, name in [(m1, '1_卡册主界面_章奖改纪念卡.png'), (m2, '2_纪念卡册列表_LV7编号卡.png'), (m3, '3_闪卡平行版_普通vs闪版.png')]:
        p = os.path.join(OUT, name); fn().save(p); print('saved', p)
