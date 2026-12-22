# -*- coding: utf-8 -*-
"""纪念卡 v5：照球星卡的稀有度做法——编号段决定专属边框（平行版色阶）+ 序列号「07/50」+ 首发标 + 评级盒展示。
离线示意：边框颜色是程序染色占位，正式框由美术画。
产出：效果图/v5_1_编号段专属边框.png、v5_2_评级盒展示.png
"""
import os, math
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageChops
import make_mockups as v1
import make_mockups_v4 as v4

OUT = v1.OUT


def recolor_frame(card, mode):
    w, h = card.size
    t = int(w * 0.035)
    m = v1.frame_mask(w, h, t)
    r, g, b = card.convert('RGB').split()
    lum = ImageEnhance.Brightness(card.convert('L')).enhance(1.15)
    if mode == 'rainbow':  # 1/1 超级折射：彩虹流光框
        band = Image.new('RGB', (w, h)); px = band.load()
        for y in range(h):
            for x in range(w):
                if x < t or y < t or x >= w - t or y >= h - t:
                    k = (x + y) / 60.0
                    px[x, y] = (int(128 + 127 * math.sin(k)), int(128 + 127 * math.sin(k + 2.1)), int(128 + 127 * math.sin(k + 4.2)))
        col = ImageChops.multiply(band, Image.merge('RGB', (lum, lum, lum)).point(lambda v: min(255, v + 60)))
    else:
        tint = {'black': (60, 55, 60), 'gold': (255, 200, 90), 'red': (235, 60, 50)}[mode]
        col = Image.merge('RGB', [lum.point(lambda v, c=c: min(255, int(v * c / 170))) for c in tint])
    out = card.convert('RGB').copy()
    out.paste(col, (0, 0), m)
    if mode == 'black':  # 黑金：框边加金线
        d = ImageDraw.Draw(out)
        d.rectangle([t // 3, t // 3, w - 1 - t // 3, h - 1 - t // 3], outline=(230, 190, 100), width=max(3, t // 6))
    return out


def serial_card(card, mode, serial, label, first=True, cw=520):
    c = recolor_frame(card, mode)
    ch = int(cw * c.height / c.width)
    c = c.resize((cw, ch), Image.LANCZOS).convert('RGBA')
    d = ImageDraw.Draw(c)
    # 签名（复用 v4 的手写体）
    sig = Image.new('RGBA', (cw, 200), (0, 0, 0, 0)); sd = ImageDraw.Draw(sig)
    sd.text((10, 5), 'Tiamat', font=v4.sfont(int(cw * 0.12)), fill=(255, 236, 190), stroke_width=2, stroke_fill=(90, 40, 10))
    sd.text((30, int(cw * 0.15)), 'To  Captain Lin', font=v4.sfont(int(cw * 0.05)), fill=(255, 236, 190), stroke_width=1, stroke_fill=(90, 40, 10))
    c.alpha_composite(sig.rotate(8, resample=Image.BICUBIC), (int(cw * 0.36), int(ch * 0.68)))
    # 球星卡式序列号：左下角烫印「07/50」
    f = v1.font(int(cw * 0.075))
    sx, sy = int(cw * 0.07), int(ch * 0.86)
    d.rounded_rectangle([sx - 10, sy - 6, sx + int(cw * 0.36), sy + int(cw * 0.1)], 8, fill=(20, 10, 6, 200), outline=(230, 190, 110), width=2)
    d.text((sx, sy - 4), serial, font=f, fill=(255, 220, 140))
    # 首发标
    if first:
        fx, fy, rr = cw - int(cw * 0.16), int(cw * 0.15), int(cw * 0.085)
        d.ellipse([fx - rr, fy - rr, fx + rr, fy + rr], fill=(150, 20, 30), outline=(255, 215, 120), width=3)
        ff = v1.font(int(rr * 0.62))
        bb = d.textbbox((0, 0), '首发', font=ff)
        d.text((fx - (bb[2] - bb[0]) // 2, fy - (bb[3] - bb[1]) // 2 - 6), '首发', font=ff, fill=(255, 235, 180))
    return c


def main():
    f1 = v1.load(v1.F1)
    tiers = [('rainbow', '1/1', '唯一款：第 1 个升满的人', '超级折射彩虹框'),
             ('black', '07/10', '编号 2~10', '黑金框'),
             ('gold', '23/50', '编号 11~50', '金框'),
             ('red', 'No.187', '第 51 个起，不限量，只编流水号', '红框（基础款）')]
    cw = 520; gap = 40
    ch = int(cw * f1.height / f1.width)
    out = Image.new('RGB', (len(tiers) * (cw + gap) + gap, ch + 330), (20, 15, 10))
    d = ImageDraw.Draw(out)
    d.text((gap, 18), '编号段决定专属边框（照球星卡的平行版色阶：编号越小，边框越稀有）', font=v1.font(40), fill=(255, 228, 170))
    for i, (mode, serial, who, frame) in enumerate(tiers):
        c = serial_card(f1, mode, serial, frame)
        x = gap + i * (cw + gap)
        if mode == 'rainbow':
            g = v1.glow(c.convert('RGB'), (255, 230, 255), radius=30, pad=30)
            out.paste(g.convert('RGB'), (x - 30, 90 - 30), g)
        out.paste(c.convert('RGB'), (x, 90), c)
        d.text((x, 110 + ch), serial + '  ' + frame, font=v1.font(36), fill=(255, 215, 140))
        d.text((x, 165 + ch), who, font=v1.font(30, False), fill=(230, 220, 200))
    d.text((gap, 225 + ch), '1/1、/10、/50 三档限量；第 51 个起不限量，只编流水号。所有 LV7 都有签名和写给你的名字。首发标只给卡首次上线那期升满的人。',
           font=v1.font(28, False), fill=(200, 190, 170))
    p = os.path.join(OUT, 'v5_1_编号段专属边框.png'); out.save(p); print('saved', p, out.size)

    # 评级盒：个人信息页「珍藏卡」用亚克力评级盒展示
    W, H = 1080, 1500
    cv = v1.bg_from(f1, 0.22).resize((W, H)).convert('RGBA')
    d = ImageDraw.Draw(cv)
    d.rectangle([0, 0, W, 100], fill=(40, 26, 14, 235)); d.text((30, 22), '玩家信息 · 珍藏卡', font=v1.font(46), fill=(255, 228, 170))
    sx0, sy0, sw, sh = 190, 150, 700, 1220
    slab = Image.new('RGBA', (sw, sh), (0, 0, 0, 0)); sd = ImageDraw.Draw(slab)
    sd.rounded_rectangle([0, 0, sw - 1, sh - 1], 36, fill=(210, 225, 235, 70), outline=(235, 245, 255, 230), width=8)
    sd.rounded_rectangle([30, 30, sw - 31, 190], 18, fill=(250, 248, 240, 240), outline=(170, 30, 40), width=5)
    sd.text((55, 45), '金冠之下  ·  提亚马特', font=v1.font(40), fill=(30, 20, 15))
    sd.text((55, 100), '07/10  黑金  ·  首发  ·  亲签', font=v1.font(34, False), fill=(60, 40, 30))
    sd.text((sw - 150, 60), '珍藏', font=v1.font(48), fill=(170, 30, 40))
    cv.alpha_composite(slab, (sx0, sy0))
    c = serial_card(f1, 'black', '07/10', '黑金框', cw=600)
    cv.alpha_composite(c, (sx0 + 50, sy0 + 220))
    gl = Image.new('RGBA', (sw, sh), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
    gd.polygon([(60, 0), (260, 0), (sw - 200, sh), (sw - 400, sh)], fill=(255, 255, 255, 28))
    cv.alpha_composite(gl, (sx0, sy0))
    d = ImageDraw.Draw(cv)
    d.text((60, 1390), '照球星卡评级盒：标签写卡名、编号、边框、首发、亲签\n别人点你的头像看到的就是这一盒', font=v1.font(26, False), fill=(230, 220, 200))
    p = os.path.join(OUT, 'v5_2_评级盒展示.png'); cv.convert('RGB').save(p); print('saved', p)


if __name__ == '__main__':
    main()
