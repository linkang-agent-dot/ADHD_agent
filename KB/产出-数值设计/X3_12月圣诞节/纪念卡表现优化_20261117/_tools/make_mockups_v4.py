# -*- coding: utf-8 -*-
"""纪念卡 v4：LV7 = 编号签名卡 + 在哪炫耀 + 卡的定制权（换装 / 换场景）。离线示意，只用现有资源。
产出：效果图/v4_1_编号签名卡.png、v4_2_在哪能看到.png、v4_3_定制权.png
"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageOps, ImageFont
import make_mockups as v1
import make_mockups_v2 as v2

OUT = v1.OUT
SCRIPT = r'C:\Windows\Fonts\segoescb.ttf'


def sfont(n):
    return ImageFont.truetype(SCRIPT, n)


def numbered(card, no='No.007', total='全球 213 张', sig='Tiamat', to='To  Captain Lin', cw=760):
    """LV7 编号签名卡：卡面本身不加特效，只多三样实物卡上才有的东西：烫金编号、她的签名、写给你的名字。"""
    t = v1.tier3_card(card)
    ch = int(cw * t.height / t.width)
    c = t.resize((cw, ch), Image.LANCZOS).convert('RGBA')
    d = ImageDraw.Draw(c)
    # 签名（手写体，斜放在右下）
    sig_l = Image.new('RGBA', (cw, 260), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sig_l)
    sd.text((20, 10), sig, font=sfont(int(cw * 0.12)), fill=(255, 236, 190, 255), stroke_width=2, stroke_fill=(90, 40, 10, 200))
    sd.text((40, int(cw * 0.15)), to, font=sfont(int(cw * 0.05)), fill=(255, 236, 190, 255), stroke_width=1, stroke_fill=(90, 40, 10, 200))
    sig_l = sig_l.rotate(8, resample=Image.BICUBIC, expand=False)
    c.alpha_composite(sig_l, (int(cw * 0.36), int(ch * 0.66)))
    # 烫金编号牌（左上）
    pw, ph = int(cw * 0.36), int(cw * 0.12)
    px, py = int(cw * 0.06), int(cw * 0.06)
    d.rounded_rectangle([px, py, px + pw, py + ph], 10, fill=(40, 16, 10, 220), outline=(230, 190, 110), width=3)
    f = v1.font(int(ph * 0.48))
    d.text((px + 16, py + int(ph * 0.12)), no, font=f, fill=(255, 220, 140))
    d.text((px + 16, py + int(ph * 0.62)), total, font=v1.font(int(ph * 0.24), False), fill=(230, 210, 170))
    return c


def page(bg):
    cv = v1.bg_from(bg, 0.3).convert('RGBA')
    d = ImageDraw.Draw(cv)
    d.rectangle([0, 0, v1.W, 110], fill=(40, 26, 14, 235))
    d.text((36, 26), '纪念卡册', font=v1.font(48), fill=(255, 228, 170))
    return cv


def main():
    f1, f2 = v1.load(v1.F1), v1.load(v1.F2)
    W, H = v1.W, v1.H

    # 1 编号签名卡：LV6 vs LV7
    a = page(f1)
    c6 = v1.tier3_card(f1).resize((760, int(760 * f1.height / f1.width)), Image.LANCZOS)
    a.paste(c6, ((W - 760) // 2, 200))
    v1.panel_title(a, 'LV6：和其他玩家手里的一模一样', '')
    b = page(f1)
    c7 = numbered(f1)
    b.alpha_composite(c7, ((W - c7.width) // 2, 200))
    v1.panel_title(b, 'LV7：只属于你的那一张', '左上烫金编号 No.007（第 7 个升满的人）· 她的签名 · 写给你的名字')
    v1.strip([a, b], os.path.join(OUT, 'v4_1_编号签名卡.png'), scale=0.6)

    # 2 在哪能看到：卡页持有者名录 / 别人看你的个人信息 / 聊天分享
    # 2a 卡页「持有者名录」
    p1 = page(f1)
    small = numbered(f1, cw=520)
    p1.alpha_composite(small, ((W - small.width) // 2, 150))
    d = ImageDraw.Draw(p1)
    y0 = 150 + small.height + 30
    d.rounded_rectangle([90, y0, W - 90, y0 + 560], 20, fill=(30, 20, 12, 235), outline=(200, 160, 90), width=3)
    v1.text_c(d, (W // 2, y0 + 20), '《金冠之下》持有者名录', v1.font(44))
    rows = [('No.001', '海风不止', 'S2550'), ('No.002', 'Kraken', 'S1170'), ('No.003', '夜航船', 'S2550'), ('…', '', ''), ('No.007', 'Captain Lin（你）', 'S330')]
    for i, (n, name, s) in enumerate(rows):
        yy = y0 + 100 + i * 82
        col = (255, 150, 110) if '你' in name else (235, 225, 205)
        d.text((150, yy), n, font=v1.font(38), fill=(255, 215, 130))
        d.text((360, yy), name, font=v1.font(38, False), fill=col)
        d.text((W - 260, yy), s, font=v1.font(34, False), fill=(190, 180, 160))
    v1.panel_title(p1, '① 卡的详情页：持有者名录', '任何人点开这张卡，都能看到前几位和你的编号')
    # 2b 别人点你头像：个人信息页的珍藏卡位
    p2 = v1.bg_from(f2, 0.22).convert('RGBA')
    d = ImageDraw.Draw(p2)
    d.rectangle([0, 0, W, 110], fill=(40, 26, 14, 235)); d.text((36, 26), '玩家信息', font=v1.font(48), fill=(255, 228, 170))
    av = ImageOps.fit(f1, (150, 150), centering=(0.5, 0.2))
    m = Image.new('L', (150, 150), 0); ImageDraw.Draw(m).ellipse([0, 0, 149, 149], fill=255)
    p2.paste(av, (70, 160), m)
    d.text((250, 170), 'Captain Lin', font=v1.font(52), fill=(255, 255, 255))
    d.text((250, 245), '战力 12,480,000   ·   S330', font=v1.font(34, False), fill=(220, 210, 190))
    d.rounded_rectangle([60, 360, W - 60, 1420], 24, fill=(25, 18, 12, 200), outline=(200, 160, 90), width=3)
    d.text((100, 385), '珍藏卡（玩家自选 1 张展示）', font=v1.font(38), fill=(255, 215, 130))
    sc = numbered(f1, cw=560)
    p2.alpha_composite(sc, ((W - sc.width) // 2, 460))
    v1.panel_title(p2, '② 别人点你的头像就能看到', '个人信息页加「珍藏卡」展示位（现有页面已显示展示英雄和贴纸）')
    # 2c 聊天分享
    p3 = Image.new('RGBA', (W, H), (33, 38, 50, 255))
    d = ImageDraw.Draw(p3)
    d.rectangle([0, 0, W, 110], fill=(25, 28, 38)); d.text((36, 26), '世界频道', font=v1.font(48), fill=(230, 230, 240))
    p3.paste(av, (40, 220), m)
    d.text((215, 210), 'Captain Lin', font=v1.font(34), fill=(255, 200, 150))
    d.rounded_rectangle([210, 260, 900, 1150], 22, fill=(52, 60, 78), outline=(200, 160, 90), width=3)
    sc2 = numbered(f1, cw=560)
    p3.alpha_composite(sc2, (240, 290))
    d.text((240, 290 + sc2.height + 12), '我的《金冠之下》 No.007', font=v1.font(36), fill=(255, 225, 160))
    d.text((40, 1250), '玩家A：卧槽 前十？', font=v1.font(36, False), fill=(220, 220, 230))
    d.text((40, 1320), '玩家B：我 No.188 …', font=v1.font(36, False), fill=(220, 220, 230))
    v1.panel_title(p3, '③ 分享到聊天', '照现有「分享英雄皮肤到聊天」做；别人点开看大图和编号')
    v1.strip([p1, p2, p3], os.path.join(OUT, 'v4_2_在哪能看到.png'), scale=0.45)

    # 3 定制权：换装 / 换场景
    human = v2.rgba(v2.HUMAN)
    a = page(f1)
    c7 = numbered(f1, cw=620); a.alpha_composite(c7, ((W - c7.width) // 2, 170))
    d = ImageDraw.Draw(a)
    y = 170 + c7.height + 40
    v1.text_c(d, (W // 2, y), '换装（只能选你拥有的她的皮肤）', v1.font(40))
    opts = [(f1, '纪念卡原装', True), (None, '二期·深渊加冕', False), (None, '圣诞皮（未拥有）', False)]
    for i, (im, name, on) in enumerate(opts):
        x = 90 + i * 320
        if im is not None:
            th = ImageOps.fit(im, (260, 260), centering=(0.5, 0.25))
        else:
            th = Image.new('RGB', (260, 260), (35, 30, 40))
            hh = v2.trim(human); hh = hh.resize((int(hh.width * 300 / hh.height), 300))
            th.paste(hh, ((260 - hh.width) // 2, 0), hh)
            if '未拥有' in name:
                th = ImageEnhance.Brightness(ImageOps.grayscale(th).convert('RGB')).enhance(0.5)
        a.paste(th, (x, y + 70))
        d.rectangle([x, y + 70, x + 260, y + 330], outline=(255, 120, 90) if on else (120, 100, 80), width=6 if on else 2)
        d.text((x, y + 345), name, font=v1.font(30, False), fill=(235, 225, 205))
    v1.panel_title(a, 'LV7 权益①：卡面换装', '换的是卡里她的衣服；编号和签名不变')
    b = page(f1)
    c7 = numbered(f1, cw=620); b.alpha_composite(c7, ((W - c7.width) // 2, 170))
    d = ImageDraw.Draw(b)
    y = 170 + c7.height + 40
    v1.text_c(d, (W // 2, y), '换场景（卡面背景）', v1.font(40))
    scenes = [('深海寝宫（原场景）', (20, 70, 100)), ('圣诞雪夜', (60, 70, 110)), ('船长室', (90, 55, 30)), ('月光甲板', (30, 40, 80))]
    for i, (name, col) in enumerate(scenes):
        x = 60 + i * 245
        if i == 0:
            th = ImageOps.fit(f1, (210, 260), centering=(0.8, 0.3))
        else:
            th = Image.new('RGB', (210, 260), col)
            ImageDraw.Draw(th).text((20, 110), '场景图\n待美术', font=v1.font(30), fill=(200, 200, 210))
        b.paste(th, (x, y + 70))
        d.rectangle([x, y + 70, x + 210, y + 330], outline=(255, 120, 90) if i == 0 else (120, 100, 80), width=6 if i == 0 else 2)
        d.text((x, y + 345), name, font=v1.font(26, False), fill=(235, 225, 205))
    v1.panel_title(b, 'LV7 权益②：卡面换场景', '场景库所有红卡共用，节日上新场景')
    v1.strip([a, b], os.path.join(OUT, 'v4_3_定制权.png'), scale=0.6)


if __name__ == '__main__':
    main()
