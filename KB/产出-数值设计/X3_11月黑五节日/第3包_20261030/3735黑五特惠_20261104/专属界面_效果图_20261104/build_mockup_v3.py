# -*- coding: utf-8 -*-
"""3735 黑五特惠专属界面 v3（2026-11-04，用户确认网上参考构图后）。
构图：中间=本档道具堆叠（参考 Epic Seven 黑五 Pack）+「额外 +XXX%」大横幅（参考 Evony）+ 三档并排卡（参考 WTM 黑五）
      + X3 现役购买按钮格式（黄价格按钮 + VIP 点胶囊 + 上方「剩余购买次数」）。只用 X3 自有素材，不搬别家图。
用法: python -X utf8 build_mockup_v3.py  -> ./竖版图_v3/*.png
复用 build_mockup.py（v2）的素材表、九档奖励与绘图工具。"""
import os
from PIL import Image, ImageDraw, ImageFilter
import build_mockup as v2
from build_mockup import L, fit, sc, text, hslice, circle, grey, W, H, GOLD, SP, PERIODS, TAGS

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "竖版图_v3"); os.makedirs(OUT, exist_ok=True)
PACK_SHOT = r"C:\ADHD_agent\KB\产出-配置生成\X3_Pack礼包截图_20260827\screenshots\pack_2022032.webp"  # 现役普通礼包 720x1280
v2.SRC.update({
    "close": SP + r"\Common\Shared\img_cm_zhizuo_guanbianniu.png",  # X3 通用弹窗关闭（棕底米 X）
    "packshot": PACK_SHOT,
})
PRICES = ["$19.99", "$49.99", "$99.99"]
VIPPT = [200, 500, 1000]  # 按钮下 VIP 点胶囊=Pack__PackPrice.Points（Price 111/116/115→200/500/1000），是购买本身送的 VIP 点，不是奖励里的道具 2022
NAMES = {"siren_exp": "驯养经验", "gem": "钻石", "vip": "100 VIP点数", "hero_token": "万能传奇信物",
         "adv_exp": "冒险阅历", "wood": "硬木板", "wood_hi": "高级木板"}
MAIN = {"siren": "siren_exp", "hero": "hero_token", "ship": "wood_hi"}
TIMELINE = [("siren", "海妖", "11/25-26", "11/25 开启"), ("hero", "英雄", "11/27-29", "11/27 开启"), ("ship", "船只", "11/30-12/01", "11/30 开启")]


def ps(box):  # 现役礼包截图裁片（720 宽坐标）
    return L("packshot").crop(box)


# ---------- 背景：v2 黑金底 ----------
background = v2.background


def header(c, d, k, remain):
    text(d, (W // 2, 70), PERIODS[k]["title"], 70, anchor="mm")
    cap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(cap).rounded_rectangle([W // 2 - 230, 120, W // 2 + 230, 168], 24, fill=(20, 14, 10, 210), outline=(150, 115, 50, 255), width=2)
    c.alpha_composite(cap)
    text(d, (W // 2, 145), "本期剩余  " + remain, 32, fill=(255, 240, 200), anchor="mm", sw=3)
    cl = fit(L("close"), w=92); c.alpha_composite(cl, (W - 120, 26))


def timeline(c, d, cur):
    """三期时间轴：已结束(灰✓) / 当期(金) / 预告(写开启日)。纯展示，不可点。"""
    xs = [220, 540, 860]; y = 222
    order = [t[0] for t in TIMELINE]; ci = order.index(cur)
    d.line([(xs[0], y), (xs[2], y)], fill=(110, 90, 50), width=4)
    d.line([(xs[0], y), (xs[ci], y)], fill=(230, 190, 100), width=4)
    for i, (k, name, date, open_) in enumerate(TIMELINE):
        x = xs[i]
        if i < ci:
            d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=(120, 110, 95)); status, col = "已结束", (150, 145, 130)
            d.line([(x - 7, y), (x - 2, y + 6), (x + 8, y - 6)], fill=(30, 30, 30), width=4)  # 对勾（字体无 ✓ 字形）
        elif i == ci:
            d.ellipse([x - 20, y - 20, x + 20, y + 20], fill=(250, 210, 110), outline=(255, 245, 200), width=3); status, col = "进行中", GOLD
        else:
            d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=(40, 34, 26), outline=(170, 150, 110), width=3); status, col = open_, (205, 195, 170)
        text(d, (x, y + 40), f"{name} {date}", 26, fill=col, anchor="mm", sw=2)
        text(d, (x, y + 72), status, 22, fill=col, anchor="mm", sw=2, b=False)


def label(c, cx, cy, s, sz=28, padx=18):
    f = v2.font(sz); w = int(f.getlength(s)) + padx * 2; h = sz + 18
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.rounded_rectangle([cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2], h // 2, fill=(28, 18, 8, 225), outline=(220, 175, 80, 255), width=2)
    c.alpha_composite(ov); text(ImageDraw.Draw(c), (cx, cy), s, sz, fill=(255, 238, 190), anchor="mm", sw=2)


def stack(c, k, sel, sold):
    """本档道具堆叠：主道具最大放前排，其余在后排错落；钻石额外撒几颗做『堆』的感觉；每样一条名字+数量标签。"""
    tier = PERIODS[k]["tiers"][sel]; nums = {ic: n for ic, _, n in tier}
    main = MAIN[k]; backs = [ic for ic, _, _ in tier if ic != main]
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([140, 440, 940, 1100], fill=(230, 170, 60, 150)); c.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
    # 后排位置（往中间收，被主道具压住一部分=堆叠）；标签放外侧，不压主道具
    MY = 830
    pos = {2: [(330, MY - 170, 260, (205, MY - 20)), (750, MY - 170, 260, (875, MY - 20))],
           3: [(320, MY - 150, 240, (200, MY - 10)), (760, MY - 150, 240, (880, MY - 10)), (540, MY - 290, 230, (540, MY - 412))]}[len(backs)]
    placed = []
    for ic, (x, y, s, lp) in zip(backs, pos):
        im = fit(L(ic), w=s); im = grey(im, 0.6) if sold else im
        c.alpha_composite(im, (x - s // 2, y - s // 2)); placed.append((ic, lp))
    if "gem" in nums:  # 撒钻：主道具脚下两侧几颗小钻，做成一堆
        for (x, y, s, r) in [(355, MY + 150, 140, -18), (735, MY + 160, 150, 15), (270, MY + 95, 105, 25), (815, MY + 100, 110, -10), (470, MY + 205, 100, 8), (620, MY + 210, 95, -6)]:
            g = fit(L("gem"), w=s).rotate(r, expand=True, resample=Image.BICUBIC); g = grey(g, 0.6) if sold else g
            c.alpha_composite(g, (x - g.size[0] // 2, y - g.size[1] // 2))
    m = fit(L(main), w=430); m = grey(m, 0.6) if sold else m
    c.alpha_composite(m, (540 - 215, MY - 215))
    for ic, (lx, ly) in placed:
        label(c, lx, ly, f"{NAMES[ic]} x{nums[ic]}", 26)
    label(c, 540, MY + 238, f"{NAMES[main]} x{nums[main]}", 34, 24)


def chip_row(c, items, y, sz=26):
    """一排名字+数量标签（B 方案：标签统一放在堆下，不压道具）。放不下自动折两行。"""
    f = v2.font(sz); ws = [int(f.getlength(s)) + (36 if sz > 24 else 28) for s in items]; gap = 10; rows = [[]]; cur = 0
    for s, w in zip(items, ws):
        if rows[-1] and cur + w + gap > W - 80:
            rows.append([]); cur = 0
        rows[-1].append((s, w)); cur += w + gap
    for ri, row in enumerate(rows):
        tot = sum(w for _, w in row) + gap * (len(row) - 1); x = (W - tot) // 2
        for s, w in row:
            label(c, x + w // 2, y + ri * (sz + 30), s, sz); x += w + gap


def stack_pile(c, k, sel, sold):
    """B 方案：压成一堆。钻石铺成底部小山，后排道具斜靠在主道具两侧并被压住大半，主道具在最前；标签统一一排放在堆下。"""
    tier = PERIODS[k]["tiers"][sel]; nums = {ic: n for ic, _, n in tier}
    main = MAIN[k]; backs = [ic for ic, _, _ in tier if ic != main]
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([180, 420, 900, 1080], fill=(230, 170, 60, 160)); c.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
    MY = 760
    pos = {2: [(400, MY - 20, 270, -14), (680, MY - 20, 270, 14)],
           3: [(385, MY + 10, 250, -14), (695, MY + 10, 250, 14), (540, MY - 150, 230, 0)]}[len(backs)]
    def put(ic, x, y, s, r=0):
        im = fit(L(ic), w=s)
        if r:
            im = im.rotate(r, expand=True, resample=Image.BICUBIC)
        im = grey(im, 0.6) if sold else im
        c.alpha_composite(im, (x - im.size[0] // 2, y - im.size[1] // 2))
    for ic, (x, y, s, r) in zip(backs, pos):
        if ic != "gem":
            put(ic, x, y, s, r)
    if "gem" in nums:  # 钻石小山：后面一层大、前面一层小，互相压住
        for (x, y, s, r) in [(300, MY + 150, 170, -20), (780, MY + 150, 170, 18), (420, MY + 190, 150, 10), (660, MY + 195, 150, -12),
                             (540, MY + 215, 140, 4), (240, MY + 215, 120, 15), (840, MY + 215, 120, -15), (360, MY + 245, 110, -6), (720, MY + 248, 110, 8)]:
            put("gem", x, y, s, r)
    put(main, 540, MY + 40, 420)
    chips = [f"{NAMES[main]} x{nums[main]}"] + [f"{NAMES[ic]} x{nums[ic]}" for ic in backs]
    chip_row(c, chips, MY + 300, 26 if len(chips) <= 3 else 22)


def bonus_banner(c, d, tag, sold):
    """『额外 +XXX%』大横幅：全页唯一的 % 数字（数值口径 A/B/C 待用户定，图上暂用 A 继承值）。"""
    x0, y0, x1, y1 = 110, 1110, W - 110, 1222
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    top, bot = ((150, 20, 20), (90, 8, 8)) if not sold else ((90, 90, 90), (55, 55, 55))
    for y in range(y0, y1):
        t = (y - y0) / (y1 - y0); od.line([(x0, y), (x1, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)) + (240,))
    mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).polygon([(x0 + 40, y0), (x1 - 40, y0), (x1, (y0 + y1) // 2), (x1 - 40, y1), (x0 + 40, y1), (x0, (y0 + y1) // 2)], fill=255)
    ov.putalpha(Image.composite(ov.getchannel("A"), Image.new("L", (W, H), 0), mask)); c.alpha_composite(ov)
    d.line([(x0 + 40, y0 + 6), (x1 - 40, y0 + 6)], fill=(240, 200, 110), width=3); d.line([(x0 + 40, y1 - 6), (x1 - 40, y1 - 6)], fill=(240, 200, 110), width=3)
    text(d, (W // 2 - 175, (y0 + y1) // 2 + 4), "额外", 44, fill=(255, 235, 190), stroke=(60, 10, 10), anchor="mm", sw=4)
    text(d, (W // 2 + 70, (y0 + y1) // 2), "+" + tag, 80, fill=(255, 222, 110), stroke=(70, 15, 5), anchor="mm", sw=6)


def guild_line(c, d):
    gi = fit(L("gem"), w=40); c.alpha_composite(gi, (W // 2 - 262, 1242))
    text(d, (W // 2 + 20, 1262), "每买一档，盟友都能领一份公会礼物", 28, fill=(240, 225, 190), anchor="mm", sw=2, b=False)


def tier_cards(c, d, k, sel, sold):
    """三档并排卡（档位切换，不是购买按钮）：选中=金描边+发光；未选=正常亮度；已购=压暗+已购章。"""
    cw, ch, y0 = 316, 250, 1310
    for i in range(3):
        x0 = 30 + i * (cw + 16); on = i == sel; bought = i in sold
        tier = PERIODS[k]["tiers"][i]; nums = {ic: n for ic, _, n in tier}; mi = MAIN[k]
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        if on:
            od.rounded_rectangle([x0 - 8, y0 - 8, x0 + cw + 8, y0 + ch + 8], 26, fill=(255, 200, 90, 90))
            ov = ov.filter(ImageFilter.GaussianBlur(8)); od = ImageDraw.Draw(ov)
        od.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], 20, fill=(38, 28, 16, 240) if on else (26, 22, 18, 235),
                             outline=(255, 214, 110, 255) if on else (150, 125, 80, 255), width=5 if on else 2)
        c.alpha_composite(ov)
        fr = fit(L("fr_gold"), w=120); ic = fit(L(mi), w=104)
        tile = Image.new("RGBA", (120, 120)); tile.alpha_composite(fr); tile.alpha_composite(ic, (8, 8))
        if bought:
            tile = grey(tile, 0.5)
        c.alpha_composite(tile, (x0 + (cw - 120) // 2, y0 + 22))
        col = (150, 145, 135) if bought else ((255, 240, 200) if on else (230, 220, 195))
        text(d, (x0 + cw // 2, y0 + 168), f"x{nums[mi]}", 36, fill=col, anchor="mm", sw=3)
        text(d, (x0 + cw // 2, y0 + 212), f"钻石 x{nums['gem']}", 24, fill=col, anchor="mm", sw=2, b=False)
        if bought:
            st = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
            sd.rounded_rectangle([x0 + cw - 112, y0 + 14, x0 + cw - 14, y0 + 58], 10, fill=(70, 70, 70, 230), outline=(200, 200, 200, 255), width=2)
            c.alpha_composite(st); text(d, (x0 + cw - 63, y0 + 36), "已购", 26, fill=(235, 235, 235), anchor="mm", sw=2)


def buy(c, d, sel, sold_out):
    """X3 现役格式：上方『剩余购买次数:N』+ 黄色价格按钮 + 下方 VIP 点胶囊（截图裁片三段拉伸，去掉原价格字）。"""
    text(d, (W // 2, 1630), f"剩余购买次数:{0 if sold_out else 1}", 34, fill=(255, 235, 195), anchor="mm", sw=3)
    btn = hslice(ps((265, 894, 457, 953)), 14, 16, 196, mirror=True)
    btn = sc(btn, 2.25)  # 196x59 -> 441x133
    if sold_out:
        btn = grey(btn, 0.7)
    bx = (W - btn.size[0]) // 2; by = 1668
    if not sold_out:  # VIP 点胶囊（先画，被按钮压住上沿，与现役一致）
        pill = sc(hslice(ps((287, 946, 436, 972)), 10, 12, 150), 2.25)
        px = (W - pill.size[0]) // 2; py = by + btn.size[1] - 20
        c.alpha_composite(pill, (px, py))
        ico = sc(ps((327, 948, 351, 969)), 2.25); c.alpha_composite(ico, (px + 70, py + 6))
        text(d, (px + 205, py + pill.size[1] // 2 + 6), str(VIPPT[sel]), 40, fill=(110, 80, 40), stroke=(250, 240, 220), anchor="mm", sw=2, b=False)
    c.alpha_composite(btn, (bx, by))
    if sold_out:
        text(d, (W // 2, by + btn.size[1] // 2), "本期已购", 54, fill=(230, 230, 230), stroke=(70, 70, 70), anchor="mm", sw=4)
    else:
        text(d, (W // 2, by + btn.size[1] // 2), PRICES[sel], 66, fill=(255, 255, 255), stroke=(110, 70, 10), anchor="mm", sw=5)


def page(k, sel, sold=(), remain="1D 22:04:48", fn=None, pile=False):
    c = Image.new("RGBA", (W, H), (12, 10, 8, 255)); background(c); d = ImageDraw.Draw(c)
    header(c, d, k, remain); timeline(c, d, k)
    so = sel in sold
    (stack_pile if pile else stack)(c, k, sel, so); d = ImageDraw.Draw(c)
    bonus_banner(c, d, TAGS[k], so); guild_line(c, d)
    tier_cards(c, d, k, sel, set(sold)); buy(c, d, sel, so)
    c.convert("RGB").save(os.path.join(OUT, fn)); print(fn)


if __name__ == "__main__":
    page("siren", 1, fn="01_海妖期_默认49档.png")
    page("hero", 2, remain="2D 13:40:05", fn="02_英雄期_切到99档.png")
    page("ship", 0, sold=(0,), remain="0D 15:20:31", fn="03_船只期_19档本期已购.png")
    page("siren", 1, fn="04_海妖期_默认49档_B压成一堆.png", pile=True)
    page("hero", 2, remain="2D 13:40:05", fn="05_英雄期_切到99档_B压成一堆.png", pile=True)
    page("ship", 0, sold=(0,), remain="0D 15:20:31", fn="06_船只期_19档本期已购_B压成一堆.png", pile=True)
