# -*- coding: utf-8 -*-
"""纪念卡表现优化 v2：红卡飞出的 4 个创意方向，离线关键帧（只用现有资源拼，不出新图）。
新增素材：提亚马特二期「深渊加冕」现有透明抠图（人形全身 + 海龙真身），和卡 111 是同一角色。
产出：效果图/v2_C1_破框而出.png、v2_C2_真身现世.png、v2_C3_一镜入卡.png、v2_C4_卡中世界溢出.png
"""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageOps
import make_mockups as v1

OUT = v1.OUT
SK = r'C:\ADHD_agent\KB\产出-本地化与美术\X3\海妖皮肤\提亚马特_二期_20261016\普通紫色_高级橙色_20261030\传奇全套_20261102'
HUMAN = os.path.join(SK, r'fullbody\legend_coronation_fullbody_candidate1_alpha_native.png')
BEAST = os.path.join(SK, r'card\legend_coronation_card_alpha_1_1_1536x2048.png')
W, H = v1.W, v1.H
CW = 760
CX0, CY0 = (W - CW) // 2, 170


def rgba(p):
    return Image.open(p).convert('RGBA')


def trim(im):
    return im.crop(im.getbbox())


def card_canvas(card, dark=0.3, glowc=None, scale=1.0):
    cv = v1.bg_from(card, dark).convert('RGBA')
    cw = int(CW * scale); ch = int(cw * card.height / card.width)
    c = card.resize((cw, ch), Image.LANCZOS).convert('RGBA')
    x, y = (W - cw) // 2, CY0 + int((1 - scale) * 300)
    if glowc:
        g = v1.glow(c.convert('RGB'), glowc)
        cv.alpha_composite(g, (x - 60, y - 60))
    else:
        cv.alpha_composite(c, (x, y))
    return cv, (x, y, cw, ch)


def paste_scaled(cv, im, h, cx, bottom, alpha=1.0, fade=0.0):
    r = trim(im)
    r = r.resize((int(r.width * h / r.height), h), Image.LANCZOS)
    if fade > 0:  # 下半部渐隐：表示身体还在卡里
        g = Image.new('L', (1, h), 255)
        f0 = int(h * (1 - fade))
        for yy in range(f0, h):
            g.putpixel((0, yy), int(255 * (1 - (yy - f0) / max(1, h - f0))))
        a = Image.composite(r.split()[3], Image.new('L', r.size, 0), g.resize(r.size))
        r.putalpha(a)
    if alpha < 1:
        a = r.split()[3].point(lambda v: int(v * alpha)); r.putalpha(a)
    cv.alpha_composite(r, (int(cx - r.width / 2), int(bottom - h)))
    return r


def outside_only(layer, rect, keep_inside_alpha=1.0):
    """layer 在卡框矩形内的部分保留（视作仍在卡里），框外部分保留（破框）。这里只是示意，不做遮挡。"""
    return layer


def empty_card(cv, rect):
    """她离开后卡内变暗变虚：表示角色已经出框。"""
    x, y, cw, ch = rect
    t = int(cw * 0.035)
    inner = cv.crop((x + t, y + t, x + cw - t, y + ch - t)).filter(ImageFilter.GaussianBlur(14))
    inner = ImageEnhance.Brightness(inner).enhance(0.45)
    cv.paste(inner, (x + t, y + t))


def bubbles(cv, n, seed, region=None, col=(190, 235, 255)):
    random.seed(seed)
    d = ImageDraw.Draw(cv)
    x0, y0, x1, y1 = region or (0, 0, W, H)
    for _ in range(n):
        x = random.randint(x0, x1); y = random.randint(y0, y1); r = random.randint(6, 34)
        d.ellipse([x - r, y - r, x + r, y + r], outline=col + (200,), width=3)
        d.ellipse([x - r // 3, y - r // 2, x, y - r // 5], fill=(255, 255, 255, 160))


def splash(cv, cx, cy, rad, seed):
    random.seed(seed)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(70):
        a = random.random() * math.pi * 2; r1 = rad * random.uniform(0.3, 1.0); r2 = r1 + random.randint(60, 220)
        w = random.randint(6, 18)
        d.line([(cx + r1 * math.cos(a), cy + r1 * math.sin(a)), (cx + r2 * math.cos(a), cy + r2 * math.sin(a))],
               fill=(150, 225, 255, 170), width=w)
    lay = lay.filter(ImageFilter.GaussianBlur(3))
    cv.alpha_composite(lay)


def caustics(cv, seed):
    random.seed(seed)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(9):
        x = random.randint(-200, W)
        d.polygon([(x, 0), (x + 120, 0), (x + 420, H), (x + 260, H)], fill=(120, 210, 255, 38))
    cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(18)))


def tint(cv, col, a):
    cv.alpha_composite(Image.new('RGBA', (W, H), col + (a,)))


def title(cv, s, sub):
    return v1.panel_title(cv, s, sub)


def main():
    f1, m2 = v1.load(v1.F1), v1.load(v1.M2)
    t3 = v1.tier3_card(f1)
    human, beast = rgba(HUMAN), rgba(BEAST)

    # ---- C1 破框而出：卡在原位，她从框里探身出来，伸手到 UI 层 ----
    a, _ = card_canvas(t3, glowc=(255, 80, 60))
    title(a, 'C1-1 红卡静置', '卡框亮红光，卡内角色开始动')
    b, (x, y, cw, ch) = card_canvas(t3)
    tint(b, (0, 0, 0), 70)
    empty_card(b, (x, y, cw, ch))
    paste_scaled(b, human, 1250, W // 2 + 40, y + ch - 120, fade=0.35)
    title(b, 'C1-2 上半身探出卡框', '头发、权杖越过金框压到界面上')
    c, (x, y, cw, ch) = card_canvas(t3, dark=0.2)
    tint(c, (0, 0, 0), 90)
    empty_card(c, (x, y, cw, ch))
    paste_scaled(c, human, 1750, W // 2 + 120, H + 260)
    title(c, 'C1-3 伸手到玩家面前', '整个人出框贴近镜头，背景压暗')
    d_, _ = card_canvas(t3, glowc=(255, 80, 60), scale=0.95)
    title(d_, 'C1-4 退回卡中、定格新姿势', '卡面换成她「回身」后的一帧')
    v1.strip([a, b, c, d_], os.path.join(OUT, 'v2_C1_破框而出.png'), scale=0.42)

    # ---- C2 真身现世：卡里冲出的是她的海龙真身 ----
    a, (x, y, cw, ch) = card_canvas(t3, glowc=(90, 200, 255))
    bubbles(a, 30, 1, (x, y, x + cw, y + ch))
    title(a, 'C2-1 卡面起水纹', '水从卡里往外涌')
    b, (x, y, cw, ch) = card_canvas(t3, dark=0.2)
    splash(b, W // 2, y + ch // 2, 260, 2)
    empty_card(b, (x, y, cw, ch))
    paste_scaled(b, beast, 1500, W // 2, y + ch - 60, fade=0.4)
    title(b, 'C2-2 海龙真身冲出', '水花炸开，龙头冲出卡框')
    c = ImageEnhance.Brightness(v1.cover(m2, W, H)).enhance(0.35).convert('RGBA')
    caustics(c, 3)
    paste_scaled(c, beast, 2100, W // 2 - 60, H + 120)
    bubbles(c, 45, 4)
    title(c, 'C2-3 盘满整屏', '真身绕屏一圈，冲着玩家停住')
    d_, (x, y, cw, ch) = card_canvas(t3, glowc=(255, 80, 60))
    bubbles(d_, 18, 5, (x - 60, y - 60, x + cw + 60, y + ch + 60))
    title(d_, 'C2-4 钻回卡里、卡变红框', '红卡定型，卡面带水光余韵')
    v1.strip([a, b, c, d_], os.path.join(OUT, 'v2_C2_真身现世.png'), scale=0.42)

    # ---- C3 一镜入卡：镜头穿过卡框进入卡中世界 ----
    frames = []
    for i, (z, cap, sub) in enumerate([(1.0, 'C3-1 镜头对准卡', '卡框四周光晕'),
                                       (1.6, 'C3-2 推进穿过卡框', '框从屏幕四边掠过'),
                                       (2.6, 'C3-3 进入卡中世界', '她回头看向镜头')]):
        cv, (x, y, cw, ch) = card_canvas(t3, glowc=(255, 120, 80) if i == 0 else None)
        if z > 1:
            src = t3.resize((int(t3.width * z), int(t3.height * z)), Image.LANCZOS)
            cx, cy = src.width // 2, int(src.height * 0.32)
            crop = src.crop((cx - W // 2, max(0, cy - H // 2), cx + W // 2, max(0, cy - H // 2) + H))
            cv = v1.cover(crop, W, H).convert('RGBA')
        frames.append(title(cv, cap, sub))
    e = v1.cover(m2, W, H).convert('RGBA')
    frames.append(title(e, 'C3-4 她把卡递给你', '回忆2 CG 代表这一帧；结尾拉回卡面'))
    v1.strip(frames, os.path.join(OUT, 'v2_C3_一镜入卡.png'), scale=0.42)

    # ---- C4 卡中世界溢出：卡里的海水、光、气泡漫出来淹没整个卡册界面 ----
    a, _ = card_canvas(t3)
    title(a, 'C4-1 卡册详情页', '正常界面')
    b, (x, y, cw, ch) = card_canvas(t3)
    caustics(b, 6); bubbles(b, 40, 7, (x - 120, y - 80, x + cw + 120, y + ch + 300))
    title(b, 'C4-2 海水从卡里漫出', '光斑、气泡越过卡框')
    c, (x, y, cw, ch) = card_canvas(t3)
    empty_card(c, (x, y, cw, ch)); tint(c, (10, 70, 110), 120); caustics(c, 8); bubbles(c, 90, 9)
    paste_scaled(c, human, 1300, W - 300, H - 120, alpha=0.9)
    title(c, 'C4-3 整个界面变成海底', '她从卡里游出，在界面里绕一圈')
    d_, (x, y, cw, ch) = card_canvas(t3, glowc=(255, 80, 60))
    tint(d_, (10, 70, 110), 40); bubbles(d_, 20, 10)
    title(d_, 'C4-4 水退回卡里', '主题粒子可复用：海妖=水，圣诞=雪')
    v1.strip([a, b, c, d_], os.path.join(OUT, 'v2_C4_卡中世界溢出.png'), scale=0.42)


if __name__ == '__main__':
    main()
