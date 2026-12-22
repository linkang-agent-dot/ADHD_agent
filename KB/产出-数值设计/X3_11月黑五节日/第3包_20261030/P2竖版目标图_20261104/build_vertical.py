# -*- coding: utf-8 -*-
"""P2 老虎机横屏帧 -> X3 竖屏(1080x1920)布局目标图。
只用 P2 原帧裁片重排（不生成、不自创元素）；X3 宿主顶栏/底栏画灰色占位。
用法: python -I build_vertical.py   输出到 ./竖版稿/
"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

ROOT = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(ROOT, "抽帧", "raw")
F5 = os.path.join(ROOT, "抽帧", "f5")
OUT = os.path.join(ROOT, "竖版稿")
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
HOST_TOP, HOST_BOT = 265, 1725          # 实测 R5 宿主：0-265 顶栏+标题倒计时；1725-1920 底部导航
BG = (20, 17, 13)
FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 26)

_cache = {}
def frame(n):
    key = n
    if key not in _cache:
        p = os.path.join(F5, n + ".png") if isinstance(n, str) else os.path.join(RAW, "f_%03d.png" % n)
        _cache[key] = Image.open(p).convert("RGBA")
    return _cache[key]

def crop(n, box):
    return frame(n).crop(box)

def feather(im, r=10):
    a = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(a)
    d.rectangle([r, r, im.size[0] - r - 1, im.size[1] - r - 1], fill=255)
    a = a.filter(ImageFilter.GaussianBlur(r / 2))
    from PIL import ImageChops
    im = im.copy(); im.putalpha(ImageChops.multiply(im.getchannel("A"), a)); return im

def sc(im, s):
    return im.resize((max(1, round(im.size[0] * s)), max(1, round(im.size[1] * s))), Image.LANCZOS)

def put(canvas, im, x, y, s=1.0, fe=0, cx=False):
    im = sc(im, s) if s != 1.0 else im
    if fe: im = feather(im, fe)
    if cx: x = (W - im.size[0]) // 2 if x is None else x - im.size[0] // 2
    canvas.alpha_composite(im, (int(x), int(y)))
    return im.size

def host(canvas):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for (y0, y1, t) in [(0, 110, "X3 宿主顶栏（活动组名）"),
                        (HOST_BOT, H, "X3 宿主占位：底部导航（返回/活动日历/页签）")]:
        d.rectangle([0, y0, W - 1, y1 - 1], fill=(60, 60, 60, 235), outline=(140, 140, 140, 255), width=3)
        tw = d.textlength(t, font=FONT)
        d.text(((W - tw) / 2, (y0 + y1) / 2 - 16), t, font=FONT, fill=(200, 200, 200, 255))
    canvas.alpha_composite(ov)

def new():
    return Image.new("RGBA", (W, H), BG + (255,))

def vstretch(src, top_end, band, bot_start, new_h):
    """src 是面板裁片；保留 [0,top_end) 和 [bot_start,end)，中间用 band=(y0,y1) 竖向拉伸填满到总高 new_h。"""
    w, h = src.size
    top = src.crop((0, 0, w, top_end)); bot = src.crop((0, bot_start, w, h))
    mid_h = new_h - top.size[1] - bot.size[1]
    mid = src.crop((0, band[0], w, band[1])).resize((w, mid_h), Image.BICUBIC)
    out = Image.new("RGBA", (w, new_h)); out.paste(top, (0, 0)); out.paste(mid, (0, top_end)); out.paste(bot, (0, top_end + mid_h))
    return out

def dim(im, k=0.35):
    rgb = ImageEnhance.Brightness(im.convert("RGB")).enhance(k).convert("RGBA"); return rgb

# ---------------- 主界面 ----------------
def main_page(spin=False):
    c = new()
    src = "g_0400" if spin else 2
    # 入口行：四个图标均分整宽
    icons = [(325, 100, 445, 218), (462, 100, 585, 218), (600, 100, 722, 218), (742, 95, 862, 218)]
    y_ent = HOST_TOP + 10
    for i, b in enumerate(icons):
        im = crop(2, b)
        put(c, im, 135 + i * 270, y_ent, s=1.25, fe=8, cx=True)
    # 机器：整机完整落在可用区（抽奖键/倍数/进行中都要露出），宽约 940
    mach = crop(src, (745, 0, 1600, 900)).copy()
    if spin:   # 转动帧里横幅压住了机器顶带 → 用待机帧同位置横带还原，横幅另贴
        mach.paste(crop(2, (745, 195, 1600, 300)), (0, 195))
    ImageDraw.Draw(mach).rectangle([0, 0, 110, 222], fill=(0, 0, 0, 0))   # 擦掉入口行「全服限购」残影
    s = 1.1
    mh = round(900 * s)
    y_m = HOST_BOT - mh - 5
    # 大奖展示：机甲 + 底座居左中，名牌在右，夹在入口行与机器之间
    y_show = y_ent + 150
    room = y_m - y_show + 40
    beast = crop(2, (300, 330, 730, 790))
    bs = room / 460
    bw, bh = put(c, beast, 400, y_show, s=bs, fe=40, cx=True)
    plate = crop(2, (285, 790, 650, 885))
    put(c, plate, 400 + bw // 2 - 20, y_show + bh // 2 - 40, s=0.95, fe=4)
    put(c, mach, (W - round(855 * s)) // 2 + 30, y_m, s=s, fe=14)
    if spin:   # 积分横幅（P2 中压在机器顶部）
        ban = crop("g_0400", (485, 200, 1105, 300))
        put(c, ban, 570, y_m + round(200 * s), s=1.1, fe=6, cx=True)
    host(c)
    return c


# ---------------- 主界面 v2（11-04 用户反馈：星璃视频区 + 大富翁式累计长条 + 福箱式排行 + 去全服限购） ----------------
CELESTE = os.path.join(ROOT, "星璃视频帧", "v_10.png")
TIERS = [85, 125, 170, 220, 280, 350, 430]          # R5 现配累计档位
BFONT = lambda n: ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", n)

def otext(d, xy, t, f, fill=(255, 255, 255, 255), stroke=(40, 22, 8, 255), sw=3, anchor="la"):
    d.text(xy, t, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke, anchor=anchor)

VIDEO = (275, 975)       # 视频展示区 y 范围
STRIP = (975, 1100)      # 累计长条
MACH_TOP = 1100

def main_page_v2(spin=False):
    c = new()
    src = "g_0400" if spin else 2
    # 1) 星璃视频展示区：满宽 cover 裁切（视频 1080x1920 竖版，取头到大腿）
    v = Image.open(CELESTE).convert("RGBA")
    vh = VIDEO[1] - VIDEO[0]
    c.alpha_composite(v.crop((0, 70, 1080, 70 + vh)), (0, VIDEO[0]))
    fade = Image.new("RGBA", (W, 120)); fd = ImageDraw.Draw(fade)
    for i in range(120): fd.line([(0, i), (W, i)], fill=BG + (int(255 * i / 119),))
    c.alpha_composite(fade, (0, VIDEO[1] - 120))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle([18, VIDEO[1] - 64, 300, VIDEO[1] - 22], 10, fill=(0, 0, 0, 150))
    d.polygon([(34, VIDEO[1] - 55), (34, VIDEO[1] - 31), (54, VIDEO[1] - 43)], fill=(255, 226, 150, 255))
    otext(d, (64, VIDEO[1] - 58), "星璃展示视频", BFONT(26), fill=(255, 226, 150, 255), sw=2)
    # 2) 福箱式排行：胶囊 + 3 个奖励（奖励图标=P2 排行第1名前3格）
    y0 = VIDEO[0] + 22
    d.rounded_rectangle([18, y0, 560, y0 + 124], 18, fill=(20, 14, 8, 190), outline=(214, 170, 80, 255), width=3)
    put(c, crop(2, (330, 100, 440, 168)), 30, y0 + 8, s=1.0, fe=6)        # 奖杯
    otext(d, (88, y0 + 106), "排行榜", BFONT(26), anchor="ms")
    for i, x0 in enumerate([810, 910, 1010]):
        put(c, crop(172, (x0, 226, x0 + 82, 306)), 175 + i * 128, y0 + 12, s=1.25)
    # 3) 入口：右侧竖排（兑换商店 / 收集任务），货币右上
    put(c, crop(2, (1365, 8, 1585, 78)), W - 245, y0, s=1.0, fe=4)
    for i, b in enumerate([(462, 100, 585, 218), (600, 100, 722, 218)]):
        put(c, crop(2, b), W - 85, y0 + 110 + i * 175, s=1.2, fe=10, cx=True)
    # 4) 大富翁式累计长条：标题+进度 / 7 档图标 / 门槛数字
    d.rounded_rectangle([12, STRIP[0], W - 12, STRIP[1] - 6], 14, fill=(28, 22, 14, 235), outline=(200, 160, 70, 255), width=3)
    otext(d, (30, STRIP[0] + 12), "累计奖励", BFONT(26), fill=(255, 226, 150, 255), sw=2)
    otext(d, (30, STRIP[0] + 52), "61/430", BFONT(30), sw=2)
    bar0, bar1 = 175, W - 40
    by = STRIP[1] - 34
    d.rounded_rectangle([bar0, by, bar1, by + 14], 7, fill=(10, 10, 10, 255))
    prog = bar0 + (bar1 - bar0) * 61 / 430
    d.rounded_rectangle([bar0, by, prog, by + 14], 7, fill=(110, 220, 60, 255))
    tier_icon = crop(2, (1318, 98, 1378, 158))
    for t in TIERS:
        x = bar0 + (bar1 - bar0) * t / 430
        x = min(x, bar1 - 30)
        put(c, tier_icon, x, STRIP[0] + 6, s=0.95, fe=4, cx=True)
        otext(d, (x, by - 4), str(t), BFONT(22), sw=2, anchor="ms")
    # 5) 老虎机：去掉 P2 顶部进度头（已由长条承接），整机缩小
    mach = crop(src, (745, 185, 1600, 900)).copy()
    if spin:
        mach.paste(crop(2, (745, 185, 1600, 300)), (0, 0))
    ImageDraw.Draw(mach).rectangle([0, 0, 110, 40], fill=(0, 0, 0, 0))
    s = (HOST_BOT - MACH_TOP - 5) / 715
    mw = round(855 * s)
    put(c, mach, (W - mw) // 2 + 25, MACH_TOP, s=s, fe=12)
    if spin:
        put(c, crop("g_0400", (485, 200, 1105, 300)), 560, MACH_TOP + 10, s=0.95, fe=6, cx=True)
    host(c)
    return c


# ---------------- 主界面 v3（11-04 用户：照福箱 UIActvCrafting，星璃 SBS + 预览播放，福箱有的都要有） ----------------
SBS = os.path.join(ROOT, "星璃SBS", "celeste_sbs_12s_rgba.png")
CBG = r"C:\x3-project\client\Assets\Res\UI\Spirits\ActvVoyage\img_Activity_voyage_blackfriday_bg_celeste.png"
SETICON = r"C:\x3-project\client\Assets\Res\UI\Spirits\HeroSupremeSet\img_hero_supremeset_icon_skin_celeste.png"
FUBOX = r"C:\Users\linkang\Pictures\X3验收\X3-9月周年庆\周年录屏\开箱W1-W2.png"
HOST_BAR = 110
GOLD = (214, 170, 80, 255)

def gold_btn(d, box, r=14):
    d.rounded_rectangle(box, r, fill=(52, 38, 18, 230), outline=GOLD, width=3)

def main_page_v3(spin=False):
    src = "g_0400" if spin else 2
    c = Image.open(CBG).convert("RGBA").resize((W, H), Image.LANCZOS)
    c = Image.alpha_composite(c, Image.new("RGBA", (W, H), (0, 0, 0, 70)))
    d = ImageDraw.Draw(c)
    # SBS 人物（福箱 Role 节点：大、略偏右，脚被下方模块压住）
    role = Image.open(SBS).crop((12, 87, 577, 1000))
    put(c, role, 680, 268, s=1.2, cx=True)   # v5：右侧整列空出给皮肤预览（SBS 人物右移放大）
    # 顶部 Top：标题 / 倒计时 / 描述 + 右上 ! 与 %
    top = Image.new("RGBA", (W, 200)); td = ImageDraw.Draw(top)
    for i in range(200): td.line([(0, i), (W, i)], fill=(0, 0, 0, int(170 * (1 - i / 200))))
    c.alpha_composite(top, (0, HOST_BAR))
    otext(d, (25, HOST_BAR + 10), "老虎机抽奖（暂名）", BFONT(46))
    d.ellipse([28, HOST_BAR + 78, 60, HOST_BAR + 110], outline=(255, 255, 255, 255), width=3)
    d.line([(44, HOST_BAR + 86), (44, HOST_BAR + 95), (51, HOST_BAR + 99)], fill=(255, 255, 255, 255), width=3)
    otext(d, (72, HOST_BAR + 76), "6D 23:59:59", BFONT(28), fill=(255, 226, 150, 255), sw=2)
    otext(d, (25, HOST_BAR + 125), "转动老虎机，赢取星璃至尊皮肤！（描述文案待定）", BFONT(26), sw=2)
    fb = Image.open(FUBOX).convert("RGBA")
    put(c, fb.crop((440, 62, 467, 90)), W - 90, HOST_BAR + 12, s=2.3)      # !
    put(c, fb.crop((440, 98, 467, 126)), W - 90, HOST_BAR + 85, s=2.3)     # %
    # 宿主顶栏（右侧货币）
    host_bar = Image.new("RGBA", (W, HOST_BAR), (60, 60, 60, 235)); hd = ImageDraw.Draw(host_bar)
    hd.rectangle([0, 0, W - 1, HOST_BAR - 1], outline=(140, 140, 140, 255), width=3)
    hd.text((24, 38), "X3 宿主顶栏（活动组名）", font=FONT, fill=(200, 200, 200, 255))
    c.alpha_composite(host_bar, (0, 0))
    put(c, crop(2, (1365, 8, 1585, 78)), W - 240, 20, s=1.0, fe=4)
    # 左：排行榜胶囊（福箱 World Ranking：露 3 奖励）
    y0 = 330
    d.rounded_rectangle([14, y0, 470, y0 + 110], 18, fill=(20, 14, 8, 200), outline=GOLD, width=3)
    put(c, crop(2, (330, 100, 440, 168)), 24, y0 + 6, s=0.9, fe=6)
    otext(d, (76, y0 + 96), "排行榜", BFONT(24), anchor="ms")
    for i, x0 in enumerate([810, 910, 1010]):
        put(c, crop(172, (x0, 226, x0 + 82, 306)), 150 + i * 105, y0 + 12, s=1.05)
    # 左：特性入口列（福箱 FeatureEntries；v5 用户：放左边，兑换商店/收集任务 HUD 去掉）
    lx = 20
    ry = 462
    gold_btn(d, [lx, ry, lx + 230, ry + 62], 30)
    d.rounded_rectangle([lx + 115, ry + 4, lx + 226, ry + 58], 26, fill=(240, 190, 70, 255))
    otext(d, (lx + 58, ry + 44), "传说", BFONT(26), anchor="ms", sw=2)
    otext(d, (lx + 170, ry + 44), "至尊", BFONT(26), anchor="ms", fill=(60, 30, 0, 255), stroke=(255, 230, 160, 255), sw=1)
    sy = ry + 76
    gold_btn(d, [lx + 4, sy, lx + 124, sy + 128], 18)
    put(c, Image.open(SETICON).convert("RGBA"), lx + 64, sy + 2, s=0.38, cx=True)
    otext(d, (lx + 64, sy + 120), "套装", BFONT(24), anchor="ms")
    px = lx + 140
    d.ellipse([px, sy + 4, px + 96, sy + 100], fill=(30, 20, 10, 210), outline=GOLD, width=4)
    d.polygon([(px + 36, sy + 28), (px + 36, sy + 76), (px + 74, sy + 52)], fill=(255, 226, 150, 255))
    otext(d, (px + 48, sy + 128), "预览播放", BFONT(24), anchor="ms")
    # 抽奖记录（福箱 Middle/Log）
    ly = 676
    lg = Image.new("RGBA", (W, H)); ld = ImageDraw.Draw(lg)
    ld.rounded_rectangle([175, ly, 820, ly + 52], 26, fill=(0, 0, 0, 150)); c.alpha_composite(lg); d = ImageDraw.Draw(c)
    otext(d, (198, ly + 37), "抽奖记录：[S330] 玩家A 抽中 三个相同 …", BFONT(22), sw=2)
    d.rounded_rectangle([826, ly + 2, 874, ly + 50], 10, fill=(52, 38, 18, 230), outline=GOLD, width=2)
    otext(d, (850, ly + 37), "≡", BFONT(28), anchor="ms", sw=1)
    MT = 740                      # v4：机器放大可压住英雄下半身（用户 11-04）
    st0, st1 = HOST_BOT - 128, HOST_BOT - 4
    # 老虎机（福箱 宝箱+开箱键 的位置；机器自带抽奖键/倍数/跳过动画）
    mach = crop(src, (745, 185, 1600, 900)).copy()
    if spin: mach.paste(crop(2, (745, 185, 1600, 300)), (0, 0))
    ImageDraw.Draw(mach).rectangle([0, 0, 110, 40], fill=(0, 0, 0, 0))
    s = (st0 - MT + 6) / 715
    put(c, mach, (W - round(855 * s)) // 2 + 30, MT, s=s, fe=12)
    if spin:
        put(c, crop("g_0400", (485, 200, 1105, 300)), 560, MT + 10, s=1.05, fe=6, cx=True)
    # 累计长条（福箱 OtherReward / 大富翁 Bonus Reward）
    d.rounded_rectangle([12, st0, W - 12, st1 - 6], 14, fill=(28, 22, 14, 235), outline=GOLD, width=3)
    otext(d, (30, st0 + 12), "累计奖励", BFONT(26), fill=(255, 226, 150, 255), sw=2)
    otext(d, (30, st0 + 52), "61/430", BFONT(30), sw=2)
    bar0, bar1 = 175, W - 40; by = st1 - 34
    d.rounded_rectangle([bar0, by, bar1, by + 14], 7, fill=(10, 10, 10, 255))
    d.rounded_rectangle([bar0, by, bar0 + (bar1 - bar0) * 61 / 430, by + 14], 7, fill=(110, 220, 60, 255))
    for t in TIERS:
        x = min(bar0 + (bar1 - bar0) * t / 430, bar1 - 30)
        put(c, crop(2, (1318, 98, 1378, 158)), x, st0 + 6, s=0.95, fe=4, cx=True)
        otext(d, (x, by - 4), str(t), BFONT(22), sw=2, anchor="ms")
    # 宿主底栏
    ov = Image.new("RGBA", (W, H - HOST_BOT), (60, 60, 60, 235)); od = ImageDraw.Draw(ov)
    od.rectangle([0, 0, W - 1, H - HOST_BOT - 1], outline=(140, 140, 140, 255), width=3)
    t = "X3 宿主占位：底部导航（返回/活动日历/页签）"; od.text(((W - od.textlength(t, font=FONT)) / 2, 80), t, font=FONT, fill=(200, 200, 200, 255))
    c.alpha_composite(ov, (0, HOST_BOT))
    return c


# ---------------- 预览播放（点「预览播放」后：全屏播星璃宣传 CG） ----------------
def preview_page():
    c = Image.open(os.path.join(ROOT, "星璃视频帧", "v_10.png")).convert("RGBA").resize((W, H))
    d = ImageDraw.Draw(c)
    put(c, crop(99, (1450, 80, 1520, 145)), W - 100, 40, s=1.2)                 # 关闭（P2 同款 X）
    d.rounded_rectangle([W // 2 - 170, H - 190, W // 2 + 170, H - 120], 34, fill=(52, 38, 18, 230), outline=GOLD, width=3)
    d.rounded_rectangle([W // 2 + 2, H - 186, W // 2 + 166, H - 124], 30, fill=(240, 190, 70, 255))
    otext(d, (W // 2 - 84, H - 141), "传说", BFONT(30), anchor="ms", sw=2)
    otext(d, (W // 2 + 84, H - 141), "至尊", BFONT(30), anchor="ms", fill=(60, 30, 0, 255), stroke=(255, 230, 160, 255), sw=1)
    d.rounded_rectangle([20, 40, 330, 96], 12, fill=(0, 0, 0, 150))
    otext(d, (36, 80), "星璃·至尊 宣传 CG", BFONT(28), fill=(255, 226, 150, 255), sw=2, anchor="ls")
    return c

# ---------------- 结果浮层 ----------------
def result_page():
    c = dim(main_page_v3(False))
    y = HOST_TOP + 150
    _, h = put(c, crop(40, (283, 98, 1318, 205)), 540, y, s=1.0, fe=4, cx=True); y += h + 30
    _, h = put(c, crop(40, (428, 232, 1172, 290)), 540, y, s=1.18, fe=4, cx=True); y += h + 50
    _, h = put(c, crop(40, (705, 330, 945, 540)), 540, y, s=1.7, fe=4, cx=True); y += h + 40
    put(c, crop(40, (432, 600, 1168, 762)), 540, y, s=1.32, fe=4, cx=True)
    host(c); return c

# ---------------- 每日收集任务 ----------------
def daily_page():
    c = dim(main_page_v3(False))
    P = crop(99, (190, 70, 1525, 835))            # 面板 + 右上关闭
    ox, oy = 190, 70
    rows_src = [(101, 240), (101, 398), (101, 556)]  # 第4-6行（f_101 滚动后）
    pitch = 158
    last_y = 660 + pitch * (len(rows_src) - 1)     # 新行起点（帧坐标）
    bot_start = 705
    new_bot = last_y + 143 + 60                     # 末行底 + 原内边距
    panel = vstretch(P, 648 - oy, (648 - oy, 656 - oy), bot_start - oy, (new_bot - oy) + (835 - bot_start))
    for i, (f, y0) in enumerate(rows_src):
        row = crop(f, (300, y0 - 10, 1245, y0 + 145))   # 含左侧轨道，保持轨道连续
        panel.alpha_composite(row, (300 - ox, 660 + pitch * i - 10 - oy))
    s = min(1060 / panel.size[0], (HOST_BOT - HOST_TOP - 40) / panel.size[1])
    put(c, panel, 540, HOST_TOP + 20, s=s, fe=26, cx=True)
    host(c); return c

# ---------------- 奖励详情 ----------------
def rules_page():
    c = dim(main_page_v3(False))
    ox, oy = 195, 80
    P = crop(53, (195, 80, 1525, 822))
    pitch = 141
    items = [("row", 54, 278, 402),              # 勋章 x8 0.20%
             ("hdr", 54, 410, 462),              # 两个一致图形
             ("row", 54, 468, 592),              # x20 25%
             ("row", 54, 608, 732)]              # x5 24.2%
    y = 228 + pitch * 3                          # f_053 已有前 3 行(228/370/510)，第 4 行起
    pos = []
    for k, f, y0, y1 in items:
        pos.append((k, f, y0, y1, y)); y += (y1 - y0) + (17 if k == "row" else 6)
    bottom_inner = y + 10
    bot_start = 758
    panel = vstretch(P, 355 - oy, (355 - oy, 367 - oy), bot_start - oy, (bottom_inner - oy) + (822 - bot_start))
    # 原第 4 行在 652 被裁一半 → 用拉伸区覆盖后重贴
    for k, f, y0, y1, yy in pos:
        x0, x1 = (330, 1272) if k == "row" else (600, 1002)
        panel.alpha_composite(crop(f, (x0, y0, x1, y1)), (x0 - ox, yy - oy))
    for i, (y0, y1) in enumerate([(370, 494), (510, 634)]):   # f_053 第 2、3 行重贴（top 段只到 355）
        panel.alpha_composite(crop(53, (330, y0, 1272, y1 + 2)), (330 - ox, y0 - oy))
    s = min(1060 / panel.size[0], (HOST_BOT - HOST_TOP - 40) / panel.size[1])
    put(c, panel, 540, HOST_TOP + 20, s=s, cx=True)
    host(c); return c

# ---------------- 兑换商店 ----------------
def shop_page():
    c = dim(main_page_v3(False))
    ox, oy = 160, 38
    P = crop(44, (160, 38, 1560, 808)).copy()
    ImageDraw.Draw(P).rectangle([0, 0, 1240 - ox, 82 - oy], fill=(0, 0, 0, 0))   # 去 FPS/背后主界面字           # 含右上货币与关闭
    rows = [(44, 395, 562), (44, 590, 750), (47, 200, 358), (47, 392, 556), (47, 585, 748)]
    pitch = 195
    last = 200 + pitch * 5
    bot_start = 585
    new_h = (last - 5 - oy) + (808 - bot_start)
    panel = vstretch(P, 372 - oy, (372 - oy, 386 - oy), bot_start - oy, new_h)
    for i, (f, y0, y1) in enumerate(rows):
        panel.alpha_composite(crop(f, (222, y0, 1368, y1)), (222 - ox, 200 + pitch * (i + 1) - oy))
    s = min(1072 / panel.size[0], (HOST_BOT - HOST_TOP - 30) / panel.size[1])
    put(c, panel, 540, HOST_TOP + 15, s=s, cx=True)
    host(c); return c

# ---------------- 排行榜 ----------------
def rank_page():
    c = dim(main_page_v3(False))
    f = 172
    L, R = (160, 430), (800, 1445)
    def hcut(y0, y1):
        a = crop(f, (L[0], y0, L[1], y1)); b = crop(f, (R[0], y0, R[1], y1))
        o = Image.new("RGBA", (a.size[0] + b.size[0], y1 - y0)); o.paste(a, (0, 0)); o.paste(b, (a.size[0], 0)); return o
    body = hcut(108, 822)
    tail = hcut(848, 862)
    b2 = Image.new('RGBA', (body.size[0], body.size[1] + tail.size[1])); b2.paste(body, (0, 0)); b2.paste(tail, (0, body.size[1])); body = b2
    ImageDraw.Draw(body).rectangle([0, 150, 14, 260], fill=body.getpixel((30, 205)))   # 去选中页签的指针
    pw = body.size[0]
    # 标题栏：左端 + 拉伸 + 标题字 + 拉伸 + 右端(含关闭)
    lt, mid, txt, rt = crop(f, (160, 33, 260, 110)), crop(f, (320, 33, 640, 110)), crop(f, (690, 33, 910, 110)), crop(f, (1335, 33, 1445, 110))
    fill = (pw - lt.size[0] - txt.size[0] - rt.size[0]) // 2
    title = Image.new("RGBA", (pw, 77)); x = 0
    for im in [lt, mid.resize((fill, 85)), txt, mid.resize((pw - lt.size[0] - txt.size[0] - rt.size[0] - fill, 85)), rt]:
        title.paste(im, (x, 0)); x += im.size[0]
    tabs = [crop(f, (50, 130, 165, 252)), crop(f, (50, 268, 172, 392))]
    tab_h = 130
    panel = Image.new("RGBA", (pw, 77 + tab_h + body.size[1]), (0, 0, 0, 0))
    panel.alpha_composite(title, (0, 0))
    panel.alpha_composite(body.crop((0, 0, pw, 8)).resize((pw, tab_h)), (0, 77))   # 页签行底=面板上沿延展
    tx = 20
    for t in tabs:
        panel.alpha_composite(t, (tx, 77 + 4)); tx += t.size[0] + 16
    panel.alpha_composite(body, (0, 77 + tab_h))
    s = min(1060 / pw, (HOST_BOT - HOST_TOP - 40) / panel.size[1])
    put(c, panel, 540, HOST_TOP + 20, s=s, cx=True)
    host(c); return c

# ---------------- 全服限购 ----------------
def limit_page():
    c = new()
    bgc = crop(150, (60, 300, 260, 500)).convert("RGB").resize((1, 1)).getpixel((0, 0))
    c = Image.new("RGBA", (W, H), bgc + (255,))
    f = 150
    y = HOST_TOP + 20
    put(c, crop(f, (1065, 62, 1360, 122)), 1060 - 295, y)                     # 货币 + 关闭
    y += 90
    _, h = put(c, crop(f, (550, 105, 1050, 205)), 540, y, s=1.35, fe=6, cx=True); y += h + 10
    _, h = put(c, crop(f, (495, 212, 1065, 268)), 540, y, s=1.25, fe=6, cx=True); y += h + 30
    _, h = put(c, crop(f, (290, 255, 1295, 712)), 540, y, s=1.07, fe=24, cx=True); y += h + 10
    _, h = put(c, crop(f, (590, 705, 1005, 748)), 540, y, s=1.4, fe=4, cx=True); y += h + 40
    _, h = put(c, crop(f, (655, 752, 925, 858)), 540, y, s=1.5, fe=4, cx=True); y += h + 30
    put(c, crop(f, (610, 862, 970, 900)), 540, y, s=1.4, fe=4, cx=True)
    host(c); return c

if __name__ == "__main__":
    pages = [("01_主界面待机", lambda: main_page_v3(False)), ("02_转动中", lambda: main_page_v3(True)),
             ("03_结果", result_page), ("04_每日任务", daily_page), ("05_奖励详情", rules_page),
             ("06_兑换商店", shop_page), ("07_排行榜", rank_page), ("08_预览播放", preview_page)]          # 08 全服限购：11-04 用户定删除
    for name, fn in pages:
        im = fn().convert("RGB")
        p = os.path.join(OUT, name + "_竖版_v5.png"); im.save(p); print(p, im.size)
