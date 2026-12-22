"""钓鱼优化 · 布局效果图（2 版 × 4 状态）拼装脚本。

只出图，不改工程。底图 = 现役视频海报 AminaIndigoPosterV6（缩到 720×1280 与实机画面对位一致）；
组件全部从 11-05 实机录屏帧上裁现役件（顶栏/页签/开始钓鱼面板/收线转轮/今日目标/渔村市集/鱼篓/右侧按钮/出鱼卡/收到物品弹窗）。
新增的只有：说明标注、「新纪录」标签、入篓飞行轨迹、水波纹（远航赛 img_regatta_ripple_ring）、雨幕（高级档；有 AI 氛围图时用它当底）。
用法：python build_layout_mockups.py   → 输出 out/<版本>_<状态>.png
"""
import math
import os
import random
import sys

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, 'ref')
OUT = os.path.join(HERE, 'out')
GEN = os.path.join(HERE, '生成图')
RIPPLE = r'C:\x3-project\client\Assets\Res\UI\Spirits\ActvGuildRegatta\img_regatta_ripple_ring.png'
W, H = 720, 1280
FONT = r'C:\Windows\Fonts\msyhbd.ttc'
FONT_L = r'C:\Windows\Fonts\msyh.ttc'


def font(size, bold=True):
    return ImageFont.truetype(FONT if bold else FONT_L, size)


def load(name):
    return Image.open(os.path.join(REF, name)).convert('RGBA')


BG = load('AminaIndigoPosterV6.jpg').resize((W, H), Image.LANCZOS)
F_IDLE = load('st_idle.png')
F_BITE = load('now_bite.png')
F_REEL = load('now_clean.png')
F_RESULT = load('st_result.png')


def crop(src, box):
    return src.crop(box)


def round_mask(img, radius=None, ellipse=False):
    m = Image.new('L', img.size, 0)
    d = ImageDraw.Draw(m)
    if ellipse:
        d.ellipse((0, 0, img.width - 1, img.height - 1), fill=255)
    else:
        d.rounded_rectangle((0, 0, img.width - 1, img.height - 1), radius or 16, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(1.2))
    out = img.copy()
    out.putalpha(m)
    return out


def feather(img, px=6):
    """矩形裁片边缘羽化，减少换位后的接缝。"""
    m = Image.new('L', img.size, 255)
    d = ImageDraw.Draw(m)
    for i in range(px):
        a = int(255 * (i + 1) / (px + 1))
        d.rectangle((i, i, img.width - 1 - i, img.height - 1 - i), outline=a)
    out = img.copy()
    out.putalpha(m)
    return out


def ui_cut(frame, box, thr=38, kill=None):
    """实机帧与干净底图逐像素相减 → 只抠出 UI 本体（洞用外轮廓填平），换底图时不带方框。"""
    d = ImageChops.difference(frame.convert('RGB').crop(box), BG.convert('RGB').crop(box)).convert('L')
    b = d.point(lambda v: 255 if v >= thr else 0).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(11))
    w, h = b.size
    for x in range(0, w, 5):
        for y in (0, h - 1):
            if b.getpixel((x, y)) == 0:
                ImageDraw.floodfill(b, (x, y), 128)
    for y in range(0, h, 5):
        for x in (0, w - 1):
            if b.getpixel((x, y)) == 0:
                ImageDraw.floodfill(b, (x, y), 128)
    m = b.point(lambda v: 0 if v == 128 else 255).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    if kill:
        ImageDraw.Draw(m).rectangle(kill, fill=0)
    c = frame.crop(box).convert('RGBA')
    c.putalpha(m)
    return c


# ---------- 现役组件 ----------
C = {
    'topbar': crop(F_IDLE, (0, 0, 720, 62)),
    'barpatch': crop(F_IDLE, (300, 0, 370, 62)),       # 盖 Fps 字样用
    'timer': crop(F_IDLE, (15, 150, 160, 192)),
    'info': crop(F_IDLE, (660, 95, 706, 141)),
    'goal': crop(F_IDLE, (25, 222, 335, 365)),
    'market': crop(F_IDLE, (20, 388, 340, 533)),
    'btn_book': crop(F_IDLE, (535, 198, 617, 318)),
    'btn_rank': crop(F_IDLE, (628, 205, 716, 318)),
    'btn_pack': crop(F_IDLE, (530, 330, 620, 445)),
    'btn_rod': crop(F_IDLE, (626, 335, 718, 468)),
    'basket': crop(F_IDLE, (52, 772, 138, 882)),
    'castpanel': crop(F_IDLE, (35, 920, 688, 1120)),
    'castbtn': crop(F_IDLE, (210, 1012, 505, 1088)),
    'chip_bait': crop(F_IDLE, (60, 942, 248, 998)),
    'chip_shell': crop(F_IDLE, (266, 942, 452, 998)),
    'chip_tool': crop(F_IDLE, (472, 942, 660, 998)),
    'rodicon': crop(F_IDLE, (78, 1012, 155, 1090)),
    'tabbar': crop(F_IDLE, (0, 1146, 720, 1280)),
    'tab_back': crop(F_IDLE, (0, 1180, 112, 1262)),
    'tab_goddess': crop(F_IDLE, (128, 1148, 236, 1270)),
    'tab_fish': crop(F_IDLE, (240, 1148, 352, 1270)),
    'tab_bp': crop(F_IDLE, (360, 1148, 472, 1270)),
    'tab_supply': crop(F_IDLE, (596, 1148, 712, 1270)),
    'reel': ui_cut(F_REEL, (100, 868, 622, 1146), kill=(280, 0, 380, 24)),
    'fishcard': crop(F_BITE, (122, 652, 598, 838)),
    'bigfish': crop(F_BITE, (262, 448, 462, 602)),
    'result': crop(F_RESULT, (38, 371, 681, 905)),
    'fishtile': crop(F_RESULT, (288, 484, 422, 618)),
}
RING = Image.open(RIPPLE).convert('RGBA')
LINE_ENTRY = (369, 893)   # 视频里鱼线入水点（海报 205/400*720, 497/711*1280）


def base(bg=None):
    im = (bg or BG).copy()
    return im


def paste(im, comp, xy, scale=1.0, alpha=None, mask='feather'):
    c = comp
    if scale != 1.0:
        c = c.resize((max(1, int(c.width * scale)), max(1, int(c.height * scale))), Image.LANCZOS)
    if mask == 'feather':
        c = feather(c)
    elif mask == 'round':
        c = round_mask(c)
    elif mask == 'ellipse':
        c = round_mask(c, ellipse=True)
    if alpha is not None:
        a = c.split()[3].point(lambda v: int(v * alpha))
        c.putalpha(a)
    im.alpha_composite(c, (int(xy[0]), int(xy[1])))
    return (int(xy[0]), int(xy[1]), int(xy[0]) + c.width, int(xy[1]) + c.height)


def topbar(im):
    im.alpha_composite(C['topbar'], (0, 0))
    im.alpha_composite(C['barpatch'], (170, 0))   # 盖掉 Fps 调试字
    im.alpha_composite(C['barpatch'], (230, 0))


def ripples(im, center, sizes=((110, 0.85), (180, 0.5), (250, 0.25)), squash=0.33):
    for sz, al in sizes:
        r = RING.resize((sz, max(4, int(sz * squash))), Image.LANCZOS)
        a = r.split()[3].point(lambda v, al=al: int(v * al))
        r.putalpha(a)
        im.alpha_composite(r, (int(center[0] - r.width / 2), int(center[1] - r.height / 2)))


def label(im, text, xy, color=(255, 214, 102), size=20, bg=(20, 20, 30, 190), pad=6, anchor='la'):
    d = ImageDraw.Draw(im)
    f = font(size)
    bb = d.textbbox(xy, text, font=f, anchor=anchor)
    box = (bb[0] - pad, bb[1] - pad, bb[2] + pad, bb[3] + pad)
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle(box, 8, fill=bg)
    im.alpha_composite(ov)
    ImageDraw.Draw(im).text(xy, text, font=f, fill=color, anchor=anchor)


def note(im, text, xy, w=300):
    """红色说明气泡（效果图批注，不是游戏 UI）。"""
    d = ImageDraw.Draw(im)
    f = font(17, bold=False)
    lines, cur = [], ''
    for ch in text:
        if d.textlength(cur + ch, font=f) > w:
            lines.append(cur)
            cur = ch
        else:
            cur += ch
    lines.append(cur)
    h = 24 * len(lines) + 10
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle((xy[0], xy[1], xy[0] + w + 16, xy[1] + h), 8, fill=(190, 30, 40, 215),
                                         outline=(255, 255, 255, 220), width=2)
    im.alpha_composite(ov)
    for i, l in enumerate(lines):
        d.text((xy[0] + 8, xy[1] + 5 + 24 * i), l, font=f, fill=(255, 255, 255))


def dashed_arc(im, p0, p1, bulge=-160, color=(255, 236, 160, 230), width=4):
    d = ImageDraw.Draw(im)
    mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 + bulge
    pts = []
    for i in range(41):
        t = i / 40
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * mx + t ** 2 * p1[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * my + t ** 2 * p1[1]
        pts.append((x, y))
    for i in range(0, 40, 2):
        d.line([pts[i], pts[i + 1]], fill=color, width=width)
    # 箭头
    ax, ay = pts[-1]
    bx, by = pts[-3]
    ang = math.atan2(ay - by, ax - bx)
    for s in (-0.5, 0.5):
        d.line([(ax, ay), (ax - 18 * math.cos(ang + s), ay - 18 * math.sin(ang + s))], fill=color, width=width)
    return pts


def record_tag(im, xy, text='新纪录'):
    """卡片上的「新纪录」标签（新增，用现役金红配色）。"""
    f = font(18)
    d = ImageDraw.Draw(im)
    tw = d.textlength(text, font=f)
    box = (xy[0], xy[1], xy[0] + tw + 26, xy[1] + 30)
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.polygon([(box[0], box[1]), (box[2], box[1]), (box[2] - 8, (box[1] + box[3]) / 2), (box[2], box[3]),
                (box[0], box[3])], fill=(196, 38, 38, 245))
    od.line([(box[0], box[1]), (box[2], box[1])], fill=(255, 210, 120, 255), width=2)
    od.line([(box[0], box[3]), (box[2], box[3])], fill=(255, 210, 120, 255), width=2)
    im.alpha_composite(ov)
    d.text((box[0] + 9, box[1] + 3), text, font=f, fill=(255, 236, 170))


def small_card(im, center, with_record=True):
    """入篓后的小卡片 = 现役出鱼卡缩 0.62 + 鱼图标 + 「新纪录」标签。"""
    card = C['fishcard'].resize((int(C['fishcard'].width * 0.62), int(C['fishcard'].height * 0.62)), Image.LANCZOS)
    x, y = int(center[0] - card.width / 2), int(center[1] - card.height / 2)
    shadow = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((x + 4, y + 8, x + card.width + 4, y + card.height + 8), 14,
                                             fill=(0, 0, 0, 120))
    im.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(6)))
    im.alpha_composite(round_mask(card, 12), (x, y))
    tile = C['fishtile'].resize((74, 74), Image.LANCZOS)
    im.alpha_composite(round_mask(tile, 10), (x - 30, y + 18))
    if with_record:
        record_tag(im, (x + card.width - 92, y - 16))
    return (x, y, x + card.width, y + card.height)


def rain(im, density=900, seed=7, length=(26, 46), alpha=(70, 150), slant=-0.28):
    rnd = random.Random(seed)
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for _ in range(density):
        x = rnd.uniform(-100, W + 100)
        y = rnd.uniform(-60, H)
        L = rnd.uniform(*length)
        a = int(rnd.uniform(*alpha))
        d.line([(x, y), (x + L * slant, y + L)], fill=(205, 220, 240, a), width=1 if rnd.random() < 0.7 else 2)
    im.alpha_composite(ov.filter(ImageFilter.GaussianBlur(0.4)))
    # 雨点打水面：小号波纹圈随机撒在海平线以下
    for _ in range(70):
        cx, cy = rnd.uniform(0, W), rnd.uniform(260, H - 160)
        sz = int(18 + (cy - 260) / (H - 420) * 46)
        r = RING.resize((sz, max(3, int(sz * 0.32))))
        r.putalpha(r.split()[3].point(lambda v: int(v * 0.45)))
        im.alpha_composite(r, (int(cx - sz / 2), int(cy)))


def storm_bg():
    """高级档底图：有 AI 生成的大雨氛围图就用它；否则用现役底图压暗 + 冷色。"""
    for n in os.listdir(GEN) if os.path.isdir(GEN) else []:
        if n.startswith('大雨夜海氛围') and n.lower().endswith(('.png', '.jpg')) and '1080x1920' in n:
            return Image.open(os.path.join(GEN, n)).convert('RGBA').resize((W, H), Image.LANCZOS), True
    b = ImageEnhance.Brightness(BG.convert('RGB')).enhance(0.62)
    b = ImageEnhance.Color(b).enhance(0.55).convert('RGBA')
    cold = Image.new('RGBA', (W, H), (40, 60, 90, 70))
    b.alpha_composite(cold)
    return b, False


def foam_overlay(im):
    """高级档 A3 暴雨碎浪层：有生成图就按透视横铺两排，否则跳过。"""
    p = os.path.join(GEN, 'A3_暴雨碎浪白沫层_1024x512.png')
    if not os.path.exists(p):
        return False
    foam = Image.open(p).convert('RGBA')
    for y0, h, sc, al in ((250, 70, 0.45, 0.35), (320, 120, 0.7, 0.45), (440, 200, 1.0, 0.55), (640, 300, 1.4, 0.6),
                          (940, 340, 1.8, 0.55)):
        w = int(1024 * sc)
        f = foam.resize((w, h), Image.LANCZOS)
        f.putalpha(f.split()[3].point(lambda v, al=al: int(v * al)))
        for x in range(-w // 4, W, w):
            im.alpha_composite(f, (x, y0))
    return True


def coverage(boxes):
    """统计海平线(y=232)以下被 UI 盖住的面积占比 → 水面露出比例。"""
    mask = Image.new('1', (W, H), 0)
    d = ImageDraw.Draw(mask)
    for b in boxes:
        d.rectangle(b, fill=1)
    water = mask.crop((0, 232, W, H))
    covered = sum(water.getdata())
    return 1 - covered / (W * (H - 232))


# ---------------- 版本 A：两侧竖排图标 ----------------
def side_icon(im, comp, xy, scale=0.72):
    return paste(im, comp, xy, scale=scale, mask='round')


def layout_A_chrome(im, collapsed_goal=True):
    boxes = []
    topbar(im)
    boxes.append((0, 0, 720, 62))
    paste(im, C['timer'], (12, 70), mask='round')
    paste(im, C['info'], (664, 70), mask='round')
    # 左列：今日目标 / 渔村市集 收成贴边小卡（点开展开原面板）
    g = C['goal'].crop((0, 0, 120, 143))       # 只留目标鱼头像 + 标题一截
    boxes.append(paste(im, g, (0, 250), scale=0.78, mask='round'))
    label(im, '今日目标 1/20', (8, 370), size=15, color=(255, 236, 170))
    m = C['market'].crop((0, 0, 120, 145))
    boxes.append(paste(im, m, (0, 400), scale=0.78, mask='round'))
    label(im, '渔村市集', (8, 520), size=15, color=(255, 236, 170))
    # 右列：成就礼包 / 精品鱼竿特卖（图鉴、排行榜、兑换已移出）
    boxes.append(side_icon(im, C['btn_pack'], (650, 250)))
    boxes.append(side_icon(im, C['btn_rod'], (650, 345)))
    # 鱼篓贴左下
    boxes.append(paste(im, C['basket'], (6, 900), scale=0.9, mask='round'))
    # 底部：精简页签（去掉鱼币兑换）
    bar = C['tabbar'].copy()
    im.alpha_composite(bar, (0, 1146))
    # 用底条纹理盖掉原 5 个页签，再按 4 个重排
    strip = C['tabbar'].crop((0, 120, 720, 134)).resize((720, 134))
    im.alpha_composite(strip, (0, 1146))
    paste(im, C['tab_back'], (0, 1180), mask=None)
    for i, k in enumerate(('tab_goddess', 'tab_fish', 'tab_bp', 'tab_supply')):
        paste(im, C[k], (140 + i * 145, 1148), mask=None)
    boxes.append((0, 1146, 720, 1280))
    return boxes


def layout_A_cast(im):
    """常态：开始钓鱼收成一条（鱼饵/海螺/工具 三枚小芯片 + 大按钮）。"""
    boxes = []
    y = 1040
    boxes.append(paste(im, C['chip_bait'], (16, y + 22), scale=0.62, mask='round'))
    boxes.append(paste(im, C['chip_shell'], (16, y + 62), scale=0.62, mask='round'))
    boxes.append(paste(im, C['chip_tool'], (586, y + 42), scale=0.62, mask='round'))
    boxes.append(paste(im, C['castbtn'], (212, y + 22), scale=1.0, mask='round'))
    return boxes


# ---------------- 版本 B：可收起抽屉 + 右侧单列 ----------------
def layout_B_chrome(im):
    boxes = []
    topbar(im)
    boxes.append((0, 0, 720, 62))
    paste(im, C['timer'], (12, 70), mask='round')
    paste(im, C['info'], (664, 70), mask='round')
    # 左侧抽屉把手（今日目标 + 市集合一，收起态）
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.rounded_rectangle((-20, 300, 46, 470), 14, fill=(236, 220, 186, 235), outline=(140, 98, 52, 255), width=3)
    im.alpha_composite(ov)
    dd = ImageDraw.Draw(im)
    f = font(17)
    for i, ch in enumerate('目标市集'):
        dd.text((12, 318 + i * 30), ch, font=f, fill=(92, 58, 26))
    dd.polygon([(34, 448), (24, 440), (24, 456)], fill=(92, 58, 26))
    boxes.append((0, 300, 46, 470))
    # 右侧单列：成就礼包 / 精品鱼竿特卖 / 鱼篓
    boxes.append(side_icon(im, C['btn_pack'], (656, 300), scale=0.68))
    boxes.append(side_icon(im, C['btn_rod'], (656, 392), scale=0.68))
    boxes.append(paste(im, C['basket'], (650, 492), scale=0.78, mask='round'))
    # 底部页签同 A（4 个）
    strip = C['tabbar'].crop((0, 120, 720, 134)).resize((720, 134))
    im.alpha_composite(C['tabbar'], (0, 1146))
    im.alpha_composite(strip, (0, 1146))
    paste(im, C['tab_back'], (0, 1180), mask=None)
    for i, k in enumerate(('tab_goddess', 'tab_fish', 'tab_bp', 'tab_supply')):
        paste(im, C[k], (140 + i * 145, 1148), mask=None)
    boxes.append((0, 1146, 720, 1280))
    return boxes


def layout_B_cast(im):
    """常态：底部居中圆角面板缩成 0.82，道具芯片两侧。"""
    boxes = []
    p = C['castpanel'].crop((0, 0, 653, 200))
    boxes.append(paste(im, p, (95, 975), scale=0.82, mask='round'))
    return boxes


def drawer_open_hint(im):
    """抽屉展开预览（小图角标）：现役今日目标 + 市集面板。"""
    pass


# ---------------- 状态 ----------------
def state_idle(ver):
    im = base()
    boxes = (layout_A_chrome if ver == 'A' else layout_B_chrome)(im)
    ripples(im, LINE_ENTRY, sizes=((90, 0.6), (150, 0.3)))
    boxes += (layout_A_cast if ver == 'A' else layout_B_cast)(im)
    return im, boxes


def state_bite(ver):
    im = base()
    boxes = (layout_A_chrome if ver == 'A' else layout_B_chrome)(im)
    ripples(im, LINE_ENTRY, sizes=((80, 0.95), (140, 0.7), (210, 0.45), (290, 0.22)))
    # 收线转轮：现役件原样，A 版下移贴底，B 版缩 0.9 居中
    if ver == 'A':
        boxes.append(paste(im, C['reel'], (99, 870), scale=1.0, mask=None))
    else:
        boxes.append(paste(im, C['reel'], (125, 900), scale=0.9, mask=None))
    label(im, '咬钩！', (LINE_ENTRY[0], LINE_ENTRY[1] - 70), size=24, color=(255, 230, 120), anchor='mm')
    return im, boxes


def state_catch(ver):
    im = base()
    boxes = (layout_A_chrome if ver == 'A' else layout_B_chrome)(im)
    basket_c = (50, 945) if ver == 'A' else (684, 530)
    # 鱼出水 → 飞进鱼篓（轨迹） → 篓抖 → 再弹小卡
    paste(im, C['bigfish'], (LINE_ENTRY[0] - 90, LINE_ENTRY[1] - 280), scale=0.8, mask='ellipse', alpha=0.55)
    dashed_arc(im, (LINE_ENTRY[0], LINE_ENTRY[1] - 220), basket_c, bulge=-140 if ver == 'A' else -260)
    t = C['fishtile'].resize((56, 56))
    im.alpha_composite(round_mask(t, 8), (basket_c[0] - 28 + (40 if ver == 'A' else -60), basket_c[1] - 80))
    d = ImageDraw.Draw(im)
    for k in range(3):   # 篓抖动线
        a = basket_c[0] + (-46 if ver == 'A' else -60) + k * 6
        d.arc((basket_c[0] - 54 - k * 8, basket_c[1] - 54 - k * 8, basket_c[0] + 54 + k * 8, basket_c[1] + 54 + k * 8),
              200, 250, fill=(255, 236, 160, 220), width=3)
    boxes.append(small_card(im, (W / 2, 780) if ver == 'A' else (W / 2 - 40, 760)))
    boxes += (layout_A_cast if ver == 'A' else layout_B_cast)(im)
    return im, boxes


def state_storm(ver):
    bg, used_ai = storm_bg()
    im = base(bg)
    used_foam = False if used_ai else foam_overlay(im)   # AI 氛围图里已画了浪，A3 另出试叠图
    rain(im, density=220 if used_ai else 900, alpha=(40, 100) if used_ai else (70, 150))
    boxes = (layout_A_chrome if ver == 'A' else layout_B_chrome)(im)
    ripples(im, LINE_ENTRY, sizes=((80, 0.95), (140, 0.7), (210, 0.45), (290, 0.22)))
    if ver == 'A':
        boxes.append(paste(im, C['reel'], (99, 870), scale=1.0, mask=None))
    else:
        boxes.append(paste(im, C['reel'], (125, 900), scale=0.9, mask=None))
    label(im, '高级鱼！', (LINE_ENTRY[0], LINE_ENTRY[1] - 70), size=24, color=(255, 120, 90), anchor='mm')
    return im, boxes, used_ai, used_foam


NOTES = {
    ('A', 'idle'): [('图鉴/排行榜/鱼币兑换 移出主界面（改独立子活动挂一个页签）', (300, 470)),
                    ('今日目标、渔村市集 收成左侧贴边小卡，点开展开原面板', (60, 600)),
                    ('开始钓鱼 收成底部一条：大按钮居中，鱼饵/海螺/工具 小芯片贴两边', (200, 900))],
    ('A', 'bite'): [('咬钩：入水点水波纹加密扩散（P2 原版 Shuibowen/Jiangchi 找回，远航赛波纹圈备选）', (300, 560))],
    ('A', 'catch'): [('鱼出水 → 沿轨迹飞进左下鱼篓 → 篓抖一下 → 再弹小卡；跳过动画=直接弹卡', (300, 470)),
                     ('小卡 = 现役出鱼卡缩小 + 鱼图标；世界纪录做成卡角「新纪录」标签', (300, 580))],
    ('A', 'storm'): [('高级档（品质超过门槛）：大雨 + 水面激烈；收线进度条同时加难', (300, 470))],
    ('B', 'idle'): [('今日目标 + 渔村市集 合成左侧抽屉，默认收起，点把手拉出', (60, 520)),
                    ('右侧单列：成就礼包 / 精品鱼竿特卖 / 鱼篓', (330, 620)),
                    ('开始钓鱼面板整体缩到 82% 贴底', (330, 880))],
    ('B', 'bite'): [('B 版收线转轮缩 90%，水面留得更多', (330, 560))],
    ('B', 'catch'): [('鱼飞进右侧鱼篓 → 篓抖 → 弹小卡（新纪录标签）', (300, 600))],
    ('B', 'storm'): [('高级档：同 A，大雨 + 激烈水面', (300, 470))],
}


def main():
    os.makedirs(OUT, exist_ok=True)
    report = []
    for ver in ('A', 'B'):
        for st, fn in (('idle', state_idle), ('bite', state_bite), ('catch', state_catch), ('storm', state_storm)):
            r = fn(ver)
            im, boxes = r[0], r[1]
            extra = r[2:] if len(r) > 2 else ()
            water = coverage([b for b in boxes if b[1] > 62 and b[1] < 1146])
            clean = im.copy()
            for text, xy in NOTES.get((ver, st), []):
                note(im, text, xy)
            label(im, f'{ver} 版 · 水面露出约 {water * 100:.0f}%', (W - 10, 1132), size=15, anchor='ra',
                  color=(200, 255, 200))
            im.convert('RGB').save(os.path.join(OUT, f'{ver}_{st}.png'))
            clean.convert('RGB').save(os.path.join(OUT, f'{ver}_{st}_无批注.png'))
            report.append((ver, st, round(water * 100), extra))
    for r in report:
        print(r)


if __name__ == '__main__':
    main()
