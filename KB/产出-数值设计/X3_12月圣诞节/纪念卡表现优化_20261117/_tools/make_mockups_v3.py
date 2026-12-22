# -*- coding: utf-8 -*-
"""纪念卡 v3：「7 级有、6 级没有」的对照效果图（只用现有资源拼，不出新图）。
素材：卡111 FINAL、提亚马特二期人形透明抠图、深渊冠铭牌框 NP_134（现成的聊天气泡框）。
产出：效果图/v3_LV6vsLV7_详情页.png、v3_LV6vsLV7_卡册列表.png、v3_LV6vsLV7_聊天.png、v3_LV6看到的觉醒预告.png
"""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageOps, ImageChops
import make_mockups as v1
import make_mockups_v2 as v2

OUT = v1.OUT
NP = r'C:\ADHD_agent\KB\产出-本地化与美术\X3\海妖皮肤\提亚马特_二期_20261016\铭牌框_NP133-135_20261105\候选A_原图标直出\NP_134_other.png'
W, H = v1.W, v1.H


def holo(card):
    """镭射闪卡：彩虹斜纹 + 闪点，屏幕叠加。正式版是 UI shader 随手机倾斜流动。"""
    w, h = card.size
    band = Image.new('RGB', (w, h))
    px = band.load()
    for y in range(h):
        for x in range(0, w):
            t = (x * 0.9 + y * 0.6) / 90.0
            px[x, y] = (int(128 + 127 * math.sin(t)), int(128 + 127 * math.sin(t + 2.1)), int(128 + 127 * math.sin(t + 4.2)))
    band = band.filter(ImageFilter.GaussianBlur(3))
    out = ImageChops.screen(card.convert('RGB'), ImageEnhance.Brightness(band).enhance(0.26))
    d = ImageDraw.Draw(out)
    random.seed(11)
    for _ in range(140):
        x, y, r = random.randint(0, w), random.randint(0, h), random.randint(1, 4)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 240))
    return out


def awakened(card, human, cw=760):
    """LV7 觉醒卡：红框 + 镭射 + 角色常驻出框 + VII 徽记。返回 RGBA 和卡在图层里的偏移。"""
    t3 = v1.tier3_card(card)
    w0, h0 = t3.size; tt = int(w0 * 0.035)
    inner = t3.crop((tt, tt, w0 - tt, h0 - tt)).filter(ImageFilter.GaussianBlur(10))
    t3.paste(ImageEnhance.Brightness(inner).enhance(0.55), (tt, tt))  # 她站出来后，卡内只剩场景
    hc = holo(t3)
    ch = int(cw * hc.height / hc.width)
    c = hc.resize((cw, ch), Image.LANCZOS)
    pad_top = 330
    lay = Image.new('RGBA', (cw + 240, ch + pad_top + 120), (0, 0, 0, 0))
    g = v1.glow(c, (255, 60, 40), radius=55, pad=120)
    lay.alpha_composite(g, (0, pad_top - 120))
    # 角色上半身越出卡框（常驻，不是一次性演出）
    r = v2.trim(human)
    hh = int(ch * 1.18)
    r = r.resize((int(r.width * hh / r.height), hh), Image.LANCZOS)
    # 只保留框上沿以上 + 框内的部分（卡内画面先压暗，表示她站到了前景）
    lay.alpha_composite(r, ((lay.width - r.width) // 2 + 40, pad_top + ch - hh + 40))
    d = ImageDraw.Draw(lay)
    # VII 徽记
    cx, cy = lay.width // 2, pad_top + ch + 20
    d.ellipse([cx - 70, cy - 70, cx + 70, cy + 70], fill=(150, 20, 30), outline=(255, 215, 120), width=8)
    f = v1.font(64)
    bb = d.textbbox((0, 0), 'VII', font=f)
    d.text((cx - (bb[2] - bb[0]) // 2, cy - 48), 'VII', font=f, fill=(255, 230, 160))
    return lay, (120, pad_top)


def lv6_card(card, cw=760):
    t = v1.tier3_card(card)
    ch = int(cw * t.height / t.width)
    return t.resize((cw, ch), Image.LANCZOS).convert('RGBA')


def page(card_bg):
    cv = v1.bg_from(card_bg, 0.3).convert('RGBA')
    d = ImageDraw.Draw(cv)
    d.rectangle([0, 0, W, 110], fill=(40, 26, 14, 235))
    d.text((36, 26), '纪念卡册', font=v1.font(48), fill=(255, 228, 170))
    return cv


def main():
    f1 = v1.load(v1.F1)
    human = v2.rgba(v2.HUMAN)

    # 1 详情页对照
    a = page(f1)
    c6 = lv6_card(f1); a.alpha_composite(c6, ((W - c6.width) // 2, 200))
    v1.badge(ImageDraw.Draw(a), (W + c6.width) // 2 - 200, 200 + c6.height - 100, '等级 6', (120, 90, 40))
    v1.panel_title(a, 'LV6：卡还是一张卡', '框内画面，3 秒小动态')
    b = page(f1)
    aw, (ox, oy) = awakened(f1, human)
    b.alpha_composite(aw, ((W - aw.width) // 2, 200 - oy + 40))
    v1.panel_title(b, 'LV7 觉醒：她常驻站出卡框', '镭射闪卡随手机倾斜流光 · 燃金红框 · VII 徽记')
    v1.strip([a, b], os.path.join(OUT, 'v3_LV6vsLV7_详情页.png'), scale=0.6)

    # 2 卡册列表：一排 4 张，第 4 张是 LV7
    others = [v1.load(v1.F1), v1.load(v1.F2), v1.load(v1.F1)]
    out = Image.new('RGBA', (1500, 900), (30, 22, 14, 255))
    d = ImageDraw.Draw(out)
    d.text((24, 14), '卡册列表：LV7 那张一眼能认出来（其余为 LV1~6）', font=v1.font(38), fill=(255, 228, 170))
    x = 30
    for i, im in enumerate(others):
        t = ImageOps.fit(v1.tier3_card(im) if i < 2 else im, (300, 450))
        out.paste(t, (x, 250)); d.text((x + 8, 720), ['LV6', 'LV3', 'LV5（金卡）'][i], font=v1.font(36), fill=(230, 210, 170))
        x += 340
    aw_small = awakened(f1, human, cw=300)[0]
    out.alpha_composite(aw_small, (x - 120, 250 - aw_small.height + 450 + 120 + 20))
    d.text((x + 8, 800), 'LV7 觉醒', font=v1.font(36), fill=(255, 120, 90))
    out.convert('RGB').save(os.path.join(OUT, 'v3_LV6vsLV7_卡册列表.png')); print('saved list')

    # 3 聊天：别人看得见
    np_ = Image.open(NP).convert('RGBA')
    out = Image.new('RGBA', (1500, 620), (33, 38, 50, 255))
    d = ImageDraw.Draw(out)
    d.text((24, 14), '聊天里别人看得见：LV7 解锁专属聊天框（复用现成的铭牌框系统）', font=v1.font(36), fill=(255, 228, 170))
    # LV6 普通
    d.ellipse([40, 120, 150, 230], fill=(120, 140, 170)); d.text((175, 105), '玩家A（金冠之下 LV6）', font=v1.font(30), fill=(220, 220, 220))
    d.rounded_rectangle([175, 150, 700, 250], 18, fill=(70, 80, 100)); d.text((205, 178), '今晚打飞艇吗？', font=v1.font(34, False), fill=(255, 255, 255))
    # LV7 专属框
    av = ImageOps.fit(v1.load(v1.F1), (110, 110), centering=(0.5, 0.2))
    m = Image.new('L', (110, 110), 0); ImageDraw.Draw(m).ellipse([0, 0, 109, 109], fill=255)
    out.paste(av, (40, 360), m)
    d.ellipse([34, 354, 156, 476], outline=(255, 90, 60), width=6)
    d.text((175, 330), '玩家B（金冠之下 LV7 觉醒）', font=v1.font(30), fill=(255, 150, 120))
    bub = np_.resize((int(np_.width * 2.4), int(np_.height * 1.25)), Image.LANCZOS)
    out.alpha_composite(bub, (165, 370))
    d.text((240, 440), '今晚打飞艇吗？', font=v1.font(34), fill=(255, 255, 255))
    d.text((720, 420), '← 示意用现成的「深渊·黄金冠」框；\n   正式为每张红卡出 1 个专属框', font=v1.font(28, False), fill=(200, 200, 200))
    out.convert('RGB').save(os.path.join(OUT, 'v3_LV6vsLV7_聊天.png')); print('saved chat')

    # 4 LV6 时看到的觉醒预告（制造想要）
    a = page(f1)
    c6 = lv6_card(f1, 470); a.alpha_composite(c6, (40, 330))
    aw, _ = awakened(f1, human, cw=360)
    g = ImageOps.grayscale(aw.convert('RGB')); g = ImageEnhance.Brightness(g).enhance(0.45).convert('RGBA'); g.putalpha(aw.split()[3])
    a.alpha_composite(g, (W - g.width - 10, 150))
    d = ImageDraw.Draw(a)
    d.rounded_rectangle([600, 1180, 1000, 1280], 24, fill=(120, 20, 30, 230), outline=(255, 210, 120), width=4)
    v1.text_c(d, (800, 1198), '差 1 级 · 觉醒', v1.font(46))
    v1.panel_title(a, 'LV6 时就看得到 LV7 的样子', '右侧灰色剪影常驻；点开播一遍觉醒演出预览')
    a.convert('RGB').resize((W // 2, H // 2)).save(os.path.join(OUT, 'v3_LV6看到的觉醒预告.png')); print('saved teaser')


if __name__ == '__main__':
    main()
