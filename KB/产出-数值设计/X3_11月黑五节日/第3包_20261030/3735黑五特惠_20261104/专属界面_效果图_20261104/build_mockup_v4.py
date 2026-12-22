# -*- coding: utf-8 -*-
"""3735 黑五特惠专属界面 v4（2026-11-04 用户看 v3 后）：
- 去掉三期时间轴；去掉公会礼物说明
- 上方三个「包装」区分 $19.99/$49.99/$99.99（同一款黑金包装按档放大+加光），点哪个切哪档
- 中间一个黑金容器装着/溢出本档道具：A=黑金礼物盒（anniv_box_frost_open）、B=宝箱（chest_handbook_kraken）
- 下方照 v2 列出本档全部奖励格子；「额外 +%」横幅往高放（图上用 A 继承值，口径待用户定）
- 礼包内容（建议值，待用户拍板后按 x3-numerical-design 重算 ROI 再改配置）：海妖每档加渊海秘币(1143)；船只改卖通用技能碎片(55000)
用法: python -X utf8 build_mockup_v4.py -> ./竖版图_v4/*.png"""
import os
from PIL import Image, ImageDraw, ImageFilter
import build_mockup as v2
import build_mockup_v3 as v3
from build_mockup import L, fit, sc, text, grey, W, H, GOLD, SP, PERIODS, TAGS

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "竖版图_v4"); os.makedirs(OUT, exist_ok=True)
AD = SP + r"\ActivityImg_Download"
v2.SRC.update({
    "siren_coin": AD + r"\icon_item_SirenWheel.png",                                  # 1143 渊海秘币
    "skill_frag": SP + r"\ShipModification\ShipSkillIcon\icon_global_fragments.png",  # 55000 通用技能碎片
    "box_close": AD + r"\img_Activity_anniv_box_frost_close.png",   # 黑金礼物盒（合）
    "box_open": AD + r"\img_Activity_anniv_box_frost_open.png",     # 黑金礼物盒（开）
    "chest": SP + r"\ActivityImg\img_Activity_chest_handbook_kraken.png",  # 宝箱（自带溢出宝石）
})
NAMES = dict(v3.NAMES, siren_coin="渊海秘币", skill_frag="通用技能碎片")
PRICES = v3.PRICES
VIPPT = v3.VIPPT
# 九档内容（v4 建议）：海妖加渊海秘币 5/12/25（≈海妖转盘直购 10/25/50 的一半）；船只主卖通用技能碎片 10/25/50（≈船只技能商店 20/50/100 的一半），保留高级木板、去掉硬木板。
# 现有道具数量暂不动；确认后按 x3-numerical-design 重算，总价值不超原口径（届时下调驯养经验/高级木板抵掉新增价值）。
TIERS = {
    "siren": [[("siren_exp", "fr_white", "56万"), ("siren_coin", "fr_gold", "5"), ("gem", "fr_gold", "10,000"), ("vip", "fr_blue", "100")],
              [("siren_exp", "fr_white", "140万"), ("siren_coin", "fr_gold", "12"), ("gem", "fr_gold", "25,000"), ("vip", "fr_blue", "250")],
              [("siren_exp", "fr_white", "280万"), ("siren_coin", "fr_gold", "25"), ("gem", "fr_gold", "50,000"), ("vip", "fr_blue", "500")]],
    "hero": PERIODS["hero"]["tiers"],
    "ship": [[("skill_frag", "fr_gold", "10"), ("wood_hi", "fr_purple", "210"), ("gem", "fr_gold", "10,000"), ("vip", "fr_blue", "100")],
             [("skill_frag", "fr_gold", "25"), ("wood_hi", "fr_purple", "510"), ("gem", "fr_gold", "25,000"), ("vip", "fr_blue", "250")],
             [("skill_frag", "fr_gold", "50"), ("wood_hi", "fr_purple", "1,000"), ("gem", "fr_gold", "50,000"), ("vip", "fr_blue", "500")]],
}
NEW = {"siren_coin", "skill_frag"}  # 图上标「新增·建议数量」
MAIN = {"siren": "siren_exp", "hero": "hero_token", "ship": "skill_frag"}


def header(c, d, k, remain):
    text(d, (W // 2, 66), PERIODS[k]["title"], 68, anchor="mm")
    cap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(cap).rounded_rectangle([W // 2 - 220, 116, W // 2 + 220, 162], 23, fill=(20, 14, 10, 210), outline=(150, 115, 50, 255), width=2)
    c.alpha_composite(cap); text(d, (W // 2, 140), "本期剩余  " + remain, 30, fill=(255, 240, 200), anchor="mm", sw=3)
    c.alpha_composite(fit(L("close"), w=88), (W - 116, 24))


def packagings(c, d, sel, sold, kind):
    """上方三个包装=档位切换。同款黑金包装按档放大、光效递增。
    选中：包装上浮+金色光圈+金底价格签+下方指示三角；未选：正常亮度+深底金字价格签（清楚可点）；已购：压暗+已购章。"""
    art = L("box_close") if kind == "box" else L("chest")
    xs = [190, 540, 890]; sizes = [170, 205, 240]; base_y = 430
    for i in range(3):
        x = xs[i]; s = sizes[i]; on = i == sel; bought = i in sold
        lift = 18 if on else 0
        if on:
            halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(halo).ellipse([x - s * 0.75, base_y - s - 40 - lift, x + s * 0.75, base_y + 20 - lift], fill=(255, 205, 90, 170))
            c.alpha_composite(halo.filter(ImageFilter.GaussianBlur(28)))
        else:
            soft = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(soft).ellipse([x - s * 0.55, base_y - s * 0.75, x + s * 0.55, base_y + 5], fill=(200, 150, 60, 40 + 25 * i))
            c.alpha_composite(soft.filter(ImageFilter.GaussianBlur(24)))
        im = fit(art, w=s)
        if bought:
            im = grey(im, 0.55)
        c.alpha_composite(im, (x - im.size[0] // 2, base_y - im.size[1] - lift))
        # 价格签
        pw, ph, py = 200, 52, base_y + 34
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        if bought:
            od.rounded_rectangle([x - pw // 2, py - ph // 2, x + pw // 2, py + ph // 2], 26, fill=(70, 70, 70, 235), outline=(150, 150, 150, 255), width=2)
        elif on:
            od.rounded_rectangle([x - pw // 2, py - ph // 2, x + pw // 2, py + ph // 2], 26, fill=(242, 196, 80, 255), outline=(255, 245, 200, 255), width=3)
        else:
            od.rounded_rectangle([x - pw // 2, py - ph // 2, x + pw // 2, py + ph // 2], 26, fill=(30, 22, 12, 235), outline=(215, 170, 80, 255), width=2)
        c.alpha_composite(ov)
        if bought:
            text(d, (x, py), "已购", 30, fill=(225, 225, 225), stroke=(50, 50, 50), anchor="mm", sw=2)
        else:
            text(d, (x, py), PRICES[i], 32, fill=(70, 35, 0) if on else (255, 225, 140), stroke=(255, 240, 200) if on else (20, 10, 0), anchor="mm", sw=1 if on else 2)
        if on:  # 指向中间大容器的小三角
            d.polygon([(x - 16, py + 34), (x + 16, py + 34), (x, py + 52)], fill=(242, 196, 80))


def container(c, d, k, sel, sold, kind):
    """中间黑金容器装着/溢出本档道具：先画容器，再把道具压在开口处，前沿撒钻石=溢出来。"""
    tier = TIERS[k][sel]; nums = {ic: n for ic, _, n in tier}; main = MAIN[k]
    others = [ic for ic, _, _ in tier if ic not in (main, "gem")]
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([160, 600, 920, 1170], fill=(230, 170, 60, 150)); c.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
    g = (lambda im: grey(im, 0.6)) if sold else (lambda im: im)
    if kind == "box":
        box = fit(L("box_open"), w=540); bx, by = (W - box.size[0]) // 2, 1125 - box.size[1]
        mouth_y = by + int(box.size[1] * 0.40)
    else:
        box = fit(L("chest"), w=500); bx, by = (W - box.size[0]) // 2, 1125 - box.size[1]
        mouth_y = by + int(box.size[1] * 0.42)
    # 后排道具（从开口里探出来）
    back_pos = [(370, mouth_y - 30, 180, -14), (710, mouth_y - 30, 180, 14), (540, mouth_y - 130, 170, 0)]
    for ic, (x, y, s, r) in zip(others, back_pos):
        im = g(fit(L(ic), w=s).rotate(r, expand=True, resample=Image.BICUBIC)); c.alpha_composite(im, (x - im.size[0] // 2, y - im.size[1] // 2))
    c.alpha_composite(g(box), (bx, by))
    # 主道具压在开口正中，前沿溢出钻石
    m = g(fit(L(main), w=310)); c.alpha_composite(m, (540 - m.size[0] // 2, mouth_y - 190))
    if "gem" in nums:
        for (x, y, s, r) in [(330, 1070, 120, -18), (750, 1075, 125, 16), (440, 1108, 105, 8), (640, 1110, 105, -10), (240, 1112, 95, 20), (845, 1114, 95, -14)]:
            im = g(fit(L("gem"), w=s).rotate(r, expand=True, resample=Image.BICUBIC)); c.alpha_composite(im, (x - im.size[0] // 2, y - im.size[1] // 2))


def bonus_banner(c, d, tag, sold, y0=1150):
    x0, x1, y1 = 120, W - 120, y0 + 104
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    top, bot = ((160, 22, 22), (95, 8, 8)) if not sold else ((90, 90, 90), (55, 55, 55))
    for y in range(y0, y1):
        t = (y - y0) / (y1 - y0); od.line([(x0, y), (x1, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)) + (245,))
    mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).polygon([(x0 + 40, y0), (x1 - 40, y0), (x1, (y0 + y1) // 2), (x1 - 40, y1), (x0 + 40, y1), (x0, (y0 + y1) // 2)], fill=255)
    ov.putalpha(Image.composite(ov.getchannel("A"), Image.new("L", (W, H), 0), mask)); c.alpha_composite(ov)
    d.line([(x0 + 40, y0 + 6), (x1 - 40, y0 + 6)], fill=(240, 200, 110), width=3); d.line([(x0 + 40, y1 - 6), (x1 - 40, y1 - 6)], fill=(240, 200, 110), width=3)
    text(d, (W // 2 - 175, (y0 + y1) // 2 + 4), "额外", 42, fill=(255, 235, 190), stroke=(60, 10, 10), anchor="mm", sw=4)
    text(d, (W // 2 + 70, (y0 + y1) // 2), "+" + tag, 78, fill=(255, 222, 110), stroke=(70, 15, 5), anchor="mm", sw=6)


def reward_grid(c, d, k, sel, sold, y0=1290):
    """照 v2：本档全部奖励格子（品质框+图标+数量）；新增道具角标『新』。"""
    tier = TIERS[k][sel]; n = len(tier); cell = 180; gap = 26
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.rounded_rectangle([50, y0, W - 50, y0 + 300], 26, fill=(16, 11, 6, 225), outline=(214, 170, 80, 255), width=3)
    c.alpha_composite(ov)
    text(d, (W // 2, y0 + 36), "本档奖励", 30, fill=(255, 226, 150), anchor="mm", sw=2)
    sx = (W - (n * cell + (n - 1) * gap)) // 2
    for i, (ic, fr, num) in enumerate(tier):
        x = sx + i * (cell + gap); y = y0 + 72
        tile = Image.new("RGBA", (cell, cell)); tile.alpha_composite(fit(L(fr), w=cell))
        icn = fit(L(ic), w=int(cell * 0.82)); tile.alpha_composite(icn, ((cell - icn.size[0]) // 2, (cell - icn.size[1]) // 2))
        if sold:
            tile = grey(tile)
        c.alpha_composite(tile, (x, y))
        text(d, (x + cell - 10, y + cell - 10), "x" + num, 32, fill=(255, 255, 255), anchor="rs", sw=4)
        if ic in NEW:
            b = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(b).rounded_rectangle([x - 6, y - 6, x + 58, y + 30], 10, fill=(200, 30, 30, 255))
            c.alpha_composite(b); text(d, (x + 26, y + 12), "新增", 20, fill=(255, 255, 255), anchor="mm", sw=0)
        text(d, (x + cell // 2, y + cell + 22), NAMES[ic], 22, fill=(225, 210, 180), anchor="mm", sw=0, b=False)


def buy(c, d, sel, sold_out, by=1680):
    text(d, (W // 2, by - 36), f"剩余购买次数:{0 if sold_out else 1}", 32, fill=(255, 235, 195), anchor="mm", sw=3)
    btn = sc(v3.hslice(v3.ps((265, 894, 457, 953)), 14, 16, 196, mirror=True), 2.25)
    if sold_out:
        btn = grey(btn, 0.7)
    if not sold_out:
        pill = sc(v3.hslice(v3.ps((287, 946, 436, 972)), 10, 12, 150), 2.25)
        px = (W - pill.size[0]) // 2; py = by + btn.size[1] - 20
        c.alpha_composite(pill, (px, py)); c.alpha_composite(sc(v3.ps((327, 948, 351, 969)), 2.25), (px + 70, py + 6))
        text(d, (px + 205, py + pill.size[1] // 2 + 6), str(VIPPT[sel]), 40, fill=(110, 80, 40), stroke=(250, 240, 220), anchor="mm", sw=2, b=False)
    c.alpha_composite(btn, ((W - btn.size[0]) // 2, by))
    if sold_out:
        text(d, (W // 2, by + btn.size[1] // 2), "本期已购", 54, fill=(230, 230, 230), stroke=(70, 70, 70), anchor="mm", sw=4)
    else:
        text(d, (W // 2, by + btn.size[1] // 2), PRICES[sel], 66, fill=(255, 255, 255), stroke=(110, 70, 10), anchor="mm", sw=5)


def page(k, sel, kind, sold=(), remain="1D 22:04:48", fn=None):
    c = Image.new("RGBA", (W, H), (12, 10, 8, 255)); v2.background(c); d = ImageDraw.Draw(c)
    so = sel in sold
    header(c, d, k, remain); packagings(c, d, sel, set(sold), kind)
    container(c, d, k, sel, so, kind); d = ImageDraw.Draw(c)
    bonus_banner(c, d, TAGS[k], so); reward_grid(c, d, k, sel, so); buy(c, d, sel, so)
    c.convert("RGB").save(os.path.join(OUT, fn)); print(fn)


if __name__ == "__main__":
    for kind, tag in (("box", "A礼物盒"), ("chest", "B宝箱")):
        page("siren", 1, kind, fn=f"{tag}_01_海妖期_默认49档.png")
        page("hero", 2, kind, remain="2D 13:40:05", fn=f"{tag}_02_英雄期_切到99档.png")
        page("ship", 0, kind, sold=(0,), remain="0D 15:20:31", fn=f"{tag}_03_船只期_19档本期已购.png")
