# -*- coding: utf-8 -*-
"""3735 黑五特惠专属界面 1080x1920 竖版效果图：只用现役件裁拼（不生成图）。
v2(11-04)：黑金底+本期道具、本期限购。用法: python -X utf8 build_mockup.py  -> ./竖版图/*.png
素材来源见 SRC；缺的位置画虚线框并写明「待定/美需」。"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageEnhance

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "竖版图"); os.makedirs(OUT, exist_ok=True)
SP = r"C:\x3-project\client\Assets\Res\UI\Spirits"
KB = r"C:\ADHD_agent\KB\产出-本地化与美术\X3"
SRC = {
    "shot": os.path.join(ROOT, "ref", "chain_675.png"),  # 现役 UICombinationPack 真机截图 720x1280
    "bg": SP + r"\ActivityImg_Download\img_Activity_bf_bg_17.png",
    "ribbon": SP + r"\ActivityImg_Download\img_Activity_bf_title_elina_gold.png",
    "siren": KB + r"\海妖皮肤\提亚马特_二期_20261016\头像候选_20261030\_references\02_coronation_final_beast_design.png",
    "temple": SP + r"\ActivityImg_Download\img_Activity_bf_preorder_bg.png",
    "ship": SP + r"\ItemIcons\icon_global_ship_skin_5.png",
    "discount": SP + r"\Common\Shared\img_gift_bg_Discount.png",
    "fr_gold": SP + r"\CommonNew\img_cm_bg_iconkuang_gold.png", "fr_purple": SP + r"\CommonNew\img_cm_bg_Purple.png",
    "fr_blue": SP + r"\CommonNew\img_cm_bg_blue.png", "fr_white": SP + r"\Common\Shared\img_cm_bg_iconkuang.png",
    "gem": SP + r"\ItemIconsHigh\icon_global_gem.png", "vip": SP + r"\Vip\icon_global_vip.png",
    "siren_exp": SP + r"\ItemIconsHigh\img_item_SirenExp.png", "hero_token": SP + r"\Role\HeroToken\Img_Hero_Token_gold.png",
    "adv_exp": SP + r"\ItemIconsHigh\icon_item_exp.png", "wood": SP + r"\ItemIconsHigh\icon_ship_lv.png",
    "wood_hi": SP + r"\ShipModification\ShipSkillIcon\icon_global_ship_wood.png",
}
W, H = 1080, 1920
FB = r"C:\Windows\Fonts\msyhbd.ttc"; FR = r"C:\Windows\Fonts\msyh.ttc"
GOLD = (255, 226, 140)


def font(sz, b=True):
    return ImageFont.truetype(FB if b else FR, sz)


_c = {}


def L(k):
    if k not in _c:
        _c[k] = Image.open(SRC[k]).convert("RGBA")
    return _c[k]


def sc(im, s):
    return im.resize((max(1, round(im.size[0] * s)), max(1, round(im.size[1] * s))), Image.LANCZOS)


def fit(im, w=None, h=None):
    return sc(im, (w / im.size[0]) if w else (h / im.size[1]))


def shot(box, s=1.5):
    return sc(L("shot").crop(box), s)


def feather(im, r):
    a = Image.new("L", im.size, 0)
    ImageDraw.Draw(a).rectangle([r, r, im.size[0] - r - 1, im.size[1] - r - 1], fill=255)
    a = a.filter(ImageFilter.GaussianBlur(r / 2))
    im = im.copy(); im.putalpha(ImageChops.multiply(im.getchannel("A"), a)); return im


def text(d, xy, s, sz, fill=GOLD, stroke=(40, 20, 5), sw=4, anchor="la", b=True):
    d.text(xy, s, font=font(sz, b), fill=fill, stroke_width=sw, stroke_fill=stroke, anchor=anchor)


def hslice(im, cap, band_x, new_w, mirror=False):
    """横向三段：左 cap + 中间取 band_x 一列拉伸 + 右 cap（去掉原按钮上的文字）；mirror=右端用左端镜像（原右端有角标残留时）。"""
    w, h = im.size; out = Image.new("RGBA", (new_w, h))
    right = im.crop((0, 0, cap, h)).transpose(Image.FLIP_LEFT_RIGHT) if mirror else im.crop((w - cap, 0, w, h))
    out.paste(im.crop((0, 0, cap, h)), (0, 0)); out.paste(right, (new_w - cap, 0))
    out.paste(im.crop((band_x, 0, band_x + 1, h)).resize((new_w - 2 * cap, h)), (cap, 0)); return out


def keyout(im, ref, tol=60):
    """把接近 ref 色（截图里的羊皮纸底）的像素抠成透明。"""
    px = im.load(); w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if abs(r - ref[0]) + abs(g - ref[1]) + abs(b - ref[2]) < tol:
                px[x, y] = (r, g, b, 0)
    return im


def circle(im):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).ellipse([2, 2, im.size[0] - 3, im.size[1] - 3], fill=255)
    im = im.copy(); im.putalpha(ImageChops.multiply(im.getchannel("A"), m)); return im


def fade_right(im, start):
    a = im.getchannel("A").copy(); px = a.load(); w, h = im.size
    for x in range(start, w):
        k = 1 - (x - start) / (w - start)
        for y in range(h):
            px[x, y] = int(px[x, y] * k)
    im = im.copy(); im.putalpha(a); return im


def grey(im, k=0.55):
    g = ImageEnhance.Color(im).enhance(0.0); g = ImageEnhance.Brightness(g).enhance(k)
    g.putalpha(im.getchannel("A")); return g


def dashed(d, box, col=(255, 210, 120), w=4, dash=18):
    x0, y0, x1, y1 = box
    for x in range(x0, x1, dash * 2):
        d.line([(x, y0), (min(x + dash, x1), y0)], fill=col, width=w); d.line([(x, y1), (min(x + dash, x1), y1)], fill=col, width=w)
    for y in range(y0, y1, dash * 2):
        d.line([(x0, y), (x0, min(y + dash, y1))], fill=col, width=w); d.line([(x1, y), (x1, min(y + dash, y1))], fill=col, width=w)


# ---- 九档奖励（ROI表.md，!4997@5d566998） ----
PERIODS = {
    "siren": {"name": "海妖期", "date": "11/25-26", "title": "黑五特惠 · 海妖", "tiers": [
        [("siren_exp", "fr_white", "56万"), ("gem", "fr_gold", "10,000"), ("vip", "fr_blue", "100")],
        [("siren_exp", "fr_white", "140万"), ("gem", "fr_gold", "25,000"), ("vip", "fr_blue", "250")],
        [("siren_exp", "fr_white", "280万"), ("gem", "fr_gold", "50,000"), ("vip", "fr_blue", "500")]]},
    "hero": {"name": "英雄期", "date": "11/27-29", "title": "黑五特惠 · 英雄", "tiers": [
        [("hero_token", "fr_gold", "9"), ("adv_exp", "fr_white", "12,000"), ("gem", "fr_gold", "10,000"), ("vip", "fr_blue", "100")],
        [("hero_token", "fr_gold", "23"), ("adv_exp", "fr_white", "30,000"), ("gem", "fr_gold", "25,000"), ("vip", "fr_blue", "250")],
        [("hero_token", "fr_gold", "47"), ("adv_exp", "fr_white", "60,000"), ("gem", "fr_gold", "50,000"), ("vip", "fr_blue", "500")]]},
    "ship": {"name": "船只期", "date": "11/30-12/01", "title": "黑五特惠 · 船只", "tiers": [
        [("wood", "fr_white", "20,600"), ("wood_hi", "fr_purple", "210"), ("gem", "fr_gold", "10,000"), ("vip", "fr_blue", "100")],
        [("wood", "fr_white", "51,400"), ("wood_hi", "fr_purple", "510"), ("gem", "fr_gold", "25,000"), ("vip", "fr_blue", "250")],
        [("wood", "fr_white", "103,000"), ("wood_hi", "fr_purple", "1,000"), ("gem", "fr_gold", "50,000"), ("vip", "fr_blue", "500")]]},
}
PRICES = ["$19.99", "$49.99", "$99.99"]
# Pack.Tag（Pack__Pack.tsv 第38列，!4997@5d566998）：按主题不按档；从同价周特惠原样继承
# 海妖 3735001-3=1670%（=2810063/39/64）、英雄 3735004-6=1600%（=2810003-5）、船只 3735007-9=1640%（=2810027/59/60）
TAGS = {"siren": "1670%", "hero": "1600%", "ship": "1640%"}


def background(c):
    """v2：纯黑金底（用户 11-04：背景太花，只要黑金背景+卖的道具）。程序绘制：黑底 + 中部暖金光晕 + 金色细边，不需要新图。"""
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for y in range(H):  # 竖向：顶部略暖 -> 中段黑 -> 底部略暖
        t = y / H; k = max(0.0, 1 - abs(t - 0.02) / 0.25) * 0.5 + max(0.0, 1 - abs(t - 1.0) / 0.3) * 0.35
        d.line([(0, y), (W, y)], fill=(int(10 + 40 * k), int(8 + 28 * k), int(6 + 8 * k), 255))
    c.alpha_composite(ov)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([W // 2 - 430, 330, W // 2 + 430, 1030], fill=(214, 160, 60, 120))
    c.alpha_composite(glow.filter(ImageFilter.GaussianBlur(120)))
    fr = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(fr)
    fd.rectangle([14, 14, W - 15, H - 15], outline=(200, 156, 70, 255), width=3)
    fd.rectangle([24, 24, W - 25, H - 25], outline=(110, 84, 36, 255), width=1)
    for x0, y0, sx, sy in [(14, 14, 1, 1), (W - 15, 14, -1, 1), (14, H - 15, 1, -1), (W - 15, H - 15, -1, -1)]:
        fd.line([(x0, y0 + sy * 60), (x0 + sx * 60, y0)], fill=(230, 190, 100, 255), width=3)
    c.alpha_composite(fr)


def header(c, d, p, remain):
    text(d, (34, 34), p["title"], 74)
    cap = Image.new("RGBA", (W, H), (0, 0, 0, 0))  # 时间胶囊：现役样式=半透明深底 + 时钟图标（截图裁）
    ImageDraw.Draw(cap).rounded_rectangle([34, 136, 534, 187], 8, fill=(20, 14, 24, 200)); c.alpha_composite(cap)
    c.alpha_composite(shot((22, 88, 52, 118)), (40, 139)); text(d, (126, 162), "本期剩余 " + remain, 34, anchor="lm", sw=3)
    c.alpha_composite(circle(shot((646, 26, 706, 86))), (W - 124, 34))


def stepper(d, cur):
    """三期进度（顺带预告下一期）：当前期金色高亮，其余压暗。"""
    x0, y, w = 34, 212, 330
    for i, k in enumerate(["siren", "hero", "ship"]):
        p = PERIODS[k]; on = k == cur; x = x0 + i * (w + 10)
        d.rounded_rectangle([x, y, x + w, y + 56], 28, fill=(40, 28, 10) if on else (26, 24, 22), outline=(240, 196, 90) if on else (100, 92, 76), width=3)
        text(d, (x + w // 2, y + 28), f"{p['name']} {p['date']}", 26, fill=GOLD if on else (160, 155, 140), anchor="mm", sw=2)


HERO_ITEMS = {"siren": [("siren_exp", "驯养经验")], "hero": [("hero_token", "万能传奇信物")],
              "ship": [("wood_hi", "高级木板"), ("wood", "硬木板")]}


def main_visual(c, d, k, sel):
    """v2：主视觉=本期卖的道具（现成 256 图标放大），数量跟随当前档。"""
    items = HERO_ITEMS[k]; nums = {ic: n for ic, _, n in PERIODS[k]["tiers"][sel]}
    big = 400 if len(items) == 1 else 330
    gap = 60; tot = len(items) * big + (len(items) - 1) * gap; x = (W - tot) // 2
    for ic, name in items:
        im = fit(L(ic), w=big); c.alpha_composite(im, (x, 640 - big // 2 - 40))
        text(d, (x + big // 2, 900), name, 40, anchor="mm", sw=3)
        text(d, (x + big // 2, 960), "x" + nums[ic], 52, fill=(255, 255, 255), stroke=(90, 50, 0), anchor="mm", sw=4)
        x += big + gap


def tier_tabs(c, d, sel, sold):
    yel = hslice(shot((42, 1027, 232, 1082)), 26, 30, 300)
    gry = hslice(shot((265, 1027, 455, 1082)), 26, 30, 300)
    y = 1086
    for i in range(3):
        x = 45 + i * 335; on = i == sel
        c.alpha_composite(yel if on else gry, (x, y))
        text(d, (x + 150, y + 41), PRICES[i], 44, fill=(255, 255, 255) if on else (105, 95, 85),
             stroke=(120, 70, 0) if on else (235, 235, 235), sw=3, anchor="mm")
        if i in sold:
            text(d, (x + 150, y + 106), "本期已购", 26, fill=(165, 165, 165), anchor="mm", sw=2)
        else:
            text(d, (x + 150, y + 106), "本期限购 1/1", 26, anchor="mm", sw=2)


def card(c, d, rewards, sel, sold_out, tag):
    x0, y0, x1, y1 = 40, 1290, W - 40, 1680
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.rounded_rectangle([x0, y0, x1, y1], 26, fill=(14, 10, 6, 228), outline=(214, 170, 80, 255), width=4)
    od.rounded_rectangle([x0 + 10, y0 + 10, x1 - 10, y1 - 10], 20, outline=(120, 92, 40, 255), width=2)
    c.alpha_composite(ov)
    rb = fit(L("ribbon"), w=600); ry = y0 - 72; c.alpha_composite(rb, ((W - rb.size[0]) // 2, ry))
    text(d, (W // 2, ry + rb.size[1] // 2 + 2), PRICES[sel] + " 档 · 本期特惠", 32, anchor="mm", sw=3)
    n = len(rewards); cell = 196; gap = 28; sx = (W - (n * cell + (n - 1) * gap)) // 2
    for i, (ic, fr, num) in enumerate(rewards):
        x = sx + i * (cell + gap); y = y0 + 100
        tile = Image.new("RGBA", (cell, cell)); tile.alpha_composite(fit(L(fr), w=cell))
        icn = fit(L(ic), w=int(cell * 0.84)); tile.alpha_composite(icn, ((cell - icn.size[0]) // 2, (cell - icn.size[1]) // 2))
        if sold_out:
            tile = grey(tile)
        c.alpha_composite(tile, (x, y))
        text(d, (x + cell - 12, y + cell - 12), "x" + num, 34, fill=(255, 255, 255), anchor="rs", sw=4)
    dc = fit(L("discount"), w=140)
    if sold_out:
        dc = grey(dc)
    c.alpha_composite(dc, (x1 - 128, y0 - 50))
    text(d, (x1 - 58, y0 + 20), tag, 30, fill=(255, 255, 255), stroke=(140, 20, 20), sw=3, anchor="mm")
    text(d, (W // 2, y1 - 48), "每买一次，盟友得公会礼物（随机钻石/加速）", 26, fill=(200, 190, 160), anchor="mm", sw=2, b=False)


def buy(c, d, sel, sold_out):
    btn = keyout(hslice(shot((150, 1160, 560, 1232)), 90, 100, 700, mirror=True), (238, 214, 168), 90)
    if sold_out:
        btn = grey(btn, 0.7)
    x = (W - btn.size[0]) // 2; y = 1704; c.alpha_composite(btn, (x, y))
    if sold_out:
        text(d, (W // 2, y + btn.size[1] // 2), "本期已购", 52, fill=(215, 215, 215), stroke=(60, 60, 60), anchor="mm", sw=4)
    else:
        text(d, (W // 2, y + btn.size[1] // 2), PRICES[sel], 56, fill=(255, 255, 255), stroke=(20, 60, 10), anchor="mm", sw=4)
    text(d, (W // 2, y + btn.size[1] + 34), "每档本期限购 1 次 · 本期结束后不再出售", 28, anchor="mm", sw=2)


def preheat(c, d):
    text(d, (W // 2, 318), "黑五 11/27 正式开启 · 预热特惠", 36, anchor="mm", sw=3)


def page(k, sel, sold=(), remain="1D 22:04:48", fn=None):
    c = Image.new("RGBA", (W, H), (12, 10, 8, 255)); background(c)
    d = ImageDraw.Draw(c)
    main_visual(c, d, k, sel)
    header(c, d, PERIODS[k], remain); stepper(d, k)
    if k == "siren":
        preheat(c, d)
    tier_tabs(c, d, sel, set(sold))
    so = sel in sold
    card(c, d, PERIODS[k]["tiers"][sel], sel, so, TAGS[k]); buy(c, d, sel, so)
    c.convert("RGB").save(os.path.join(OUT, fn)); print(fn)


if __name__ == "__main__":
    page("siren", 1, fn="01_海妖期_预热_默认49档.png")
    page("hero", 2, remain="2D 13:40:05", fn="02_英雄期_切到99档.png")
    page("ship", 0, sold=(0,), remain="0D 15:20:31", fn="03_船只期_19档本期已购.png")
