"""月卡折扣券效果图 v1 公共件：字体 / 文本 / 贴图 / 去字（cv2.inpaint）/ 平铺擦除。
所有底图与切图都在 refs/ 和 _assets/（X3 现役截图 + 客户端现役 sprite），不在图上自创原品没有的元素。"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, cv2

ROOT = Path(__file__).resolve().parent
REF = ROOT / 'refs'
AS = ROOT / '_assets'
OUT = ROOT / 'img'
OUT.mkdir(exist_ok=True)
FONT = r'C:/x3-project/client/Assets/Res/UI/Font/P2Noto.ttf'   # 客户端现役中文字体
FONT_B = r'C:/Windows/Fonts/msyhbd.ttc'

BROWN = (74, 46, 22)
WHITE = (255, 255, 255)
YEL = (246, 241, 85)            # Text_Pack_Allowance_UI_Tips 里的 #F6F155
RED = (196, 40, 30)

# 折扣阶梯（用户 11-13 定稿）
# 用户 11-16 改：高价位照 SS 统一标 25%（$49.99→$34.99 实际让利 30%，按 SS 口径标 25%）
TIER = {4.99: (3.99, 20), 9.99: (7.99, 20), 19.99: (14.99, 25), 49.99: (34.99, 25), 99.99: (74.99, 25)}


def f(size, bold=True):
    return ImageFont.truetype(FONT_B if bold else FONT, size)


def load(p):
    return Image.open(p).convert('RGBA')


def text(img, xy, s, size, fill=WHITE, stroke=0, sfill=(60, 30, 10), anchor='la', bold=True):
    d = ImageDraw.Draw(img)
    d.text(xy, s, font=f(size, bold), fill=fill, stroke_width=stroke, stroke_fill=sfill, anchor=anchor)
    return d.textbbox(xy, s, font=f(size, bold), anchor=anchor, stroke_width=stroke)


def rich(img, xy, segs, size, stroke=0, sfill=(60, 30, 10), center=False, bold=True):
    """segs=[(文字, 颜色)...] 一行多色。center=True 时 xy 为中心点。"""
    fn = f(size, bold)
    widths = [fn.getlength(s) for s, _ in segs]
    x, y = xy
    if center:
        x -= sum(widths) / 2
        y -= size * 0.6
    d = ImageDraw.Draw(img)
    for (s, c), w in zip(segs, widths):
        d.text((x, y), s, font=fn, fill=c, stroke_width=stroke, stroke_fill=sfill)
        x += w


def paste(img, src, xy, size=None, center=False):
    s = src if isinstance(src, Image.Image) else load(src)
    if size:
        if isinstance(size, int):
            size = (size, round(s.height * size / s.width))
        s = s.resize(size, Image.LANCZOS)
    x, y = xy
    if center:
        x -= s.width // 2
        y -= s.height // 2
    img.alpha_composite(s, (int(x), int(y)))
    return (int(x), int(y), int(x) + s.width, int(y) + s.height)


def inpaint(img, rect, mode='light', thr=150, dil=5, radius=7):
    """rect 内去字：mode=light 只抹亮色像素（白字），mode=all 整块重绘。"""
    a = np.array(img.convert('RGB'))
    x0, y0, x1, y1 = rect
    m = np.zeros(a.shape[:2], np.uint8)
    if mode == 'all':
        m[y0:y1, x0:x1] = 255
    else:
        sub = a[y0:y1, x0:x1].astype(int)
        lum = sub.mean(axis=2)
        if mode == 'light':
            mm = lum > thr
        elif mode == 'dark':
            mm = lum < thr
        elif mode == 'red':      # 红色锯齿章本体（含阴影）
            mm = (sub[..., 0] - sub[..., 1] > 60) | ((sub[..., 0] > 150) & (sub[..., 1] < 120))
        elif mode == 'nonred':   # 红底上的字（ROI 角标）
            mm = (sub[..., 0] - sub[..., 1] < 90)
        else:  # 'blue'：蓝色券体
            mm = (sub[..., 2] > sub[..., 0] + 25)
        m[y0:y1, x0:x1][mm] = 255
        m = cv2.dilate(m, np.ones((dil, dil), np.uint8))
    out = cv2.inpaint(a, m, radius, cv2.INPAINT_TELEA)
    res = Image.fromarray(out).convert('RGBA')
    res.putalpha(img.getchannel('A'))
    img.paste(res)


def tile_rows(img, band, rect):
    """用一段干净的横条（band=(y0,y1)，整宽）竖向平铺覆盖 rect=(x0,y0,x1,y1)，保留左右边框。"""
    x0, y0, x1, y1 = rect
    b = img.crop((x0, band[0], x1, band[1]))
    y = y0
    while y < y1:
        h = min(b.height, y1 - y)
        img.paste(b.crop((0, 0, b.width, h)), (x0, y))
        y += h


def tile_cols(img, band, rect):
    """用一段干净的竖条（band=(x0,x1)）横向平铺覆盖 rect。"""
    x0, y0, x1, y1 = rect
    b = img.crop((band[0], y0, band[1], y1))
    x = x0
    while x < x1:
        w = min(b.width, x1 - x)
        img.paste(b.crop((0, 0, w, b.height)), (x, y0))
        x += w


def strike(img, xy, s, size, fill=WHITE, stroke=2, sfill=(90, 50, 10), anchor='mm', line=(220, 40, 30)):
    bb = text(img, xy, s, size, fill, stroke, sfill, anchor)
    d = ImageDraw.Draw(img)
    cy = (bb[1] + bb[3]) // 2
    d.line((bb[0] - 2, cy, bb[2] + 2, cy), fill=line, width=max(3, size // 9))
    return bb


def item_tile(img, icon, xy, n, size=130, label=None):
    """现役道具格：img_cm_bg_iconkuang_gold + 道具图 + 右下数量。"""
    x, y = xy
    paste(img, AS / 'img_cm_bg_iconkuang_gold.png', (x, y), (size, size))
    paste(img, icon, (x + size * 0.1, y + size * 0.06), (int(size * 0.8), int(size * 0.8)))
    text(img, (x + size - 10, y + size - 6), n, int(size * 0.24), WHITE, 3, (40, 20, 0), 'rd')
    if label:
        text(img, (x + 10, y + 6), label, int(size * 0.2), WHITE, 3, (40, 20, 0), 'la')


def gold_btn(img, center, w, h, main, sub=None, main_size=None):
    """现役金按钮 img_cm_anniu1_gold；sub=划线原价（UIBtnPurchase/Allowance 的 originalprice+line 节点）。"""
    cx, cy = center
    paste(img, AS / 'img_cm_anniu1_gold.png', (cx - w // 2, cy - h // 2), (w, h))
    if sub:
        strike(img, (cx, cy - h * 0.22), sub, int(h * 0.25), WHITE, 2, (120, 70, 0))
        text(img, (cx, cy + h * 0.14), main, main_size or int(h * 0.4), WHITE, 3, (130, 75, 0), 'mm')
    else:
        text(img, (cx, cy), main, main_size or int(h * 0.36), WHITE, 3, (130, 75, 0), 'mm')


def red_dot(img, xy, r=20):
    d = ImageDraw.Draw(img)
    x, y = xy
    d.ellipse((x - r, y - r, x + r, y + r), fill=(220, 30, 25), outline=(255, 230, 200), width=3)
    text(img, (x, y), '!', int(r * 1.4), WHITE, 0, anchor='mm')


def pending(img, xy, s='待定', size=26):
    """图上「待定」标：红底白字小签，不是游戏元素，只是评审标注。"""
    fn = f(size)
    w = fn.getlength(s) + 20
    x, y = xy
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x, y, x + w, y + size + 14), 8, fill=(230, 40, 120, 235), outline=WHITE, width=2)
    d.text((x + 10, y + 5), s, font=fn, fill=WHITE)


def save(img, name):
    p = OUT / f'{name}.png'
    img.convert('RGB').save(p, optimize=True)
    return p


def feather(img, px=10):
    """四边 alpha 渐隐，消掉裁切件的拼接方框。"""
    from PIL import ImageChops
    m = Image.new('L', img.size, 0)
    ImageDraw.Draw(m).rectangle((px, px, img.width - px, img.height - px), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(px / 2))
    out = img.copy()
    out.putalpha(ImageChops.multiply(img.getchannel('A'), m))
    return out


SEAL_SRC = (725, 718, 850, 842)   # ref_compass_chain.png 里现役 ROI 角标（Pack.Tag，「700%」）


def roi_seal(lines, size=125):
    """现役礼包 ROI 角标底板（去掉「700%」）+ 新文字，照原角标倾斜约 18°、米黄字深棕描边。lines=[(文字, 字号比例)]"""
    seal = load(REF / 'ref_compass_chain.png').crop(SEAL_SRC).copy()
    inpaint(seal, (22, 30, 104, 96), 'nonred', dil=5, radius=5)
    m = Image.new('L', seal.size, 0)
    ImageDraw.Draw(m).ellipse((3, 3, seal.width - 3, seal.height - 3), fill=255)
    from PIL import ImageChops
    seal.putalpha(ImageChops.multiply(seal.getchannel('A'), m.filter(ImageFilter.GaussianBlur(1))))
    lay = Image.new('RGBA', seal.size, (0, 0, 0, 0))
    total = sum(int(seal.width * k) for _, k in lines)
    y = seal.height / 2 - total / 2
    for t, k in lines:
        fs = int(seal.width * k)
        ImageDraw.Draw(lay).text((seal.width / 2, y + fs / 2), t, font=f(fs), fill=(238, 228, 175),
                                  stroke_width=2, stroke_fill=(90, 40, 20), anchor='mm')
        y += fs
    lay = lay.rotate(-18, resample=Image.BICUBIC, center=(seal.width / 2, seal.height / 2))
    seal.alpha_composite(lay)
    return seal.resize((size, size), Image.LANCZOS) if size != seal.width else seal


def seal_lines(off, member):
    # 用户 11-16（v2.2）：有卡没卡角标一样，只写 xx% OFF；区别只在按钮和按钮上方提示
    return [(f'{off}%', 0.27), ('OFF', 0.21)]

# 券图标：v2.6 起用新做的「月卡宝箱 + % 票券」（券图标_v1/，A 版默认；B 版在评审页并排给用户挑）
COUPON = ROOT / '券图标_v2_无月卡' / '折扣券_A_2048.png'   # 11-16 砍月卡后换成不带月卡元素的券图


def coupon_check(img, center, on=True, owned=1, size=24, dark_bg=False):
    """「使用折扣券」复选框（用户 11-16 定，照 SS：默认勾选）。切图=现役 Common/Toggle_Check_On/Off。"""
    cx, cy = center
    label = '使用折扣券'
    cnt = f'（持有 {owned}）'
    fn = f(size)
    box = int(size * 1.35)
    w = box + 8 + fn.getlength(label) + f(int(size * 0.85)).getlength(cnt)
    x = int(cx - w / 2)
    paste(img, AS / ('toggle_on.png' if on else 'toggle_off.png'), (x, cy - box // 2), (box, int(box * 56 / 54)))
    tx = x + box + 8
    col, sf = (WHITE, (60, 30, 10))
    text(img, (tx, cy), label, size, col, 3, sf, 'lm')
    text(img, (tx + fn.getlength(label), cy), cnt, int(size * 0.85), YEL, 3, sf, 'lm')
