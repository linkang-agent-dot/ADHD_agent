"""整弹窗拼合预览（非 Unity，按 BlackGoldSkinPackLayout.Apply/ApplyBonuses 的弹窗坐标手算，720x1780，加赠 3 件）。
层序照 BlackGoldSkinPackBuilder.CreatePresentation：VideoBackdrop → VideoFrame → 视频(封面) → OuterFrame → Top(TitleBg/Time) → Middle(加赠底) → DyeBg → 加赠格 → 按钮。
python compose_popup.py  → 出 现役 / 圣诞 两张并排。"""
import os
from PIL import Image, ImageDraw, ImageFont

BS = chr(92)
D = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace(BS, '/')
B2 = os.path.dirname(D)
CUR, NEW = D + '/_现役件', D + '/圣诞件'
FONT = ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc', 40)
FS = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 24)
W, H = 720, 1780

def L(p): return Image.open(p).convert('RGBA')

def sliced(im, size, l, r):   # 横向九宫格（只左右边）
    w, h = size; s = h / im.height
    left = im.crop((0, 0, l, im.height)).resize((max(1, round(l * s)), h), Image.LANCZOS)
    right = im.crop((im.width - r, 0, im.width, im.height)).resize((max(1, round(r * s)), h), Image.LANCZOS)
    mid = im.crop((l, 0, im.width - r, im.height)).resize((max(1, w - left.width - right.width), h), Image.LANCZOS)
    out = Image.new('RGBA', size); out.paste(left, (0, 0)); out.paste(mid, (left.width, 0)); out.paste(right, (left.width + mid.width, 0)); return out

def sliced9(im, size, b):    # 四边九宫格（festival_cover_bg 60px，fillCenter=false）
    w, h = size; out = Image.new('RGBA', size)
    xs = [(0, b, 0, b), (b, im.width - b, b, w - b), (im.width - b, im.width, w - b, w)]
    ys = [(0, b, 0, b), (b, im.height - b, b, h - b), (im.height - b, im.height, h - b, h)]
    for i, (sx0, sx1, dx0, dx1) in enumerate(xs):
        for j, (sy0, sy1, dy0, dy1) in enumerate(ys):
            if i == 1 and j == 1: continue
            out.alpha_composite(im.crop((sx0, sy0, sx1, sy1)).resize((dx1 - dx0, dy1 - dy0), Image.LANCZOS), (dx0, dy0))
    return out

def put(can, im, cx, cy, size, keep=False):
    im = im.copy()
    if keep: im.thumbnail(size, Image.LANCZOS)
    else: im = im.resize((round(size[0]), round(size[1])), Image.LANCZOS)
    can.alpha_composite(im, (round(cx - im.width / 2), round(cy - im.height / 2)))

XN = {'festival_fullscreen_bg': 'FrostXmasPine_TabBackdrop_1080x1920', 'hb_plate_black': 'FrostXmasPine_VideoFrame_684x1200',
      'hb_title_banner_black': 'FrostXmasPine_TitleBanner_1392x296', 'img_gift_bg_4': 'FrostXmasPine_TimeBar_104x56',
      'festival_daily_blackgold_rect': 'FrostXmasPine_BonusPanel_1320x404', 'img_heros_card_skin_title7': 'FrostXmasPine_DyeTag_360x120',
      'HoneyBlackGold_CertificateIcon': 'FrostXmasPine_CertificateIcon_512'}

def compose(xmas):
    P = (lambda n: L(f'{NEW}/{XN[n]}.png')) if xmas else (lambda n: L(f'{CUR}/{n}.png'))
    can = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if xmas:   # 客户端 MR：配了外框 → Root/BG 铺满显示外框，隐藏 OuterFrame 和 VideoBackdrop
        can.alpha_composite(L(f'{NEW}/FrostXmasPine_PopupFrame_983x2430.png').resize((W, H), Image.LANCZOS))
    else:
        bd = P('festival_fullscreen_bg'); hw, hh = W - 44, H - 71
        k = max(hw / bd.width, hh / bd.height); bd = bd.resize((round(bd.width * k), round(bd.height * k)), Image.LANCZOS)
        bd = bd.crop(((bd.width - hw) // 2, (bd.height - hh) // 2, (bd.width - hw) // 2 + hw, (bd.height - hh) // 2 + hh)); can.alpha_composite(bd, (22, 34))
    put(can, P('hb_plate_black'), 360, 787, (671, 1178))
    cover = L(f'{B2}/C_凌霜换装礼包/LS_pack_cover_608x1080.png'); put(can, cover, 360, 787, (651, 1158), keep=True)
    if not xmas: can.alpha_composite(sliced9(L(f'{CUR}/festival_cover_bg.png'), (W, H), 60))
    put(can, P('hb_title_banner_black'), 360, 80, (696, 148))
    tb = P('img_gift_bg_4'); can.alpha_composite(sliced(tb, (671, 56), 41, 43), (360 - 335, 182 - 28))
    put(can, P('festival_daily_blackgold_rect'), 360, 1475, (660, 202))
    put(can, P('img_heros_card_skin_title7'), 136.5, 250, (180, 60))
    d = ImageDraw.Draw(can)
    C = TEXT_XMAS if xmas else TEXT_CUR
    d.text((136.5, 250), '染色', fill=C['dye'], font=FS, anchor='mm')
    d.text((360, 80), '圣夜松翠特惠礼包' if xmas else '黑金至尊特惠礼包', fill=C['title'], font=FONT, anchor='mm', stroke_width=3, stroke_fill=C['title_stroke'])
    d.text((360, 182), '◷ 6天 23:59:59', fill=C['time'], font=FS, anchor='mm')
    d.text((360, 1410), '额外加赠', fill=C['bonus'], font=FS, anchor='mm', stroke_width=2, stroke_fill=C['bonus_stroke'])
    gold = L(B2 + '/_现役参考/img_cm_bg_iconkuang_gold.png')
    for i, x in enumerate((286, 434, 582)):
        put(can, gold, x, 1500, (124, 124))
        if i == 0: put(can, P('HoneyBlackGold_CertificateIcon'), x, 1500, (99, 99), keep=True)
    head = L(B2 + '/LS/LS_Img_C_H_256x256.png'); put(can, head, 138, 1500, (116, 116), keep=True)
    d.rounded_rectangle((150, 1596, 570, 1696), 24, fill=(92, 170, 60, 255)); d.text((360, 1646), '$49.99', fill='white', font=FONT, anchor='mm')
    return can

TEXT_CUR = {'title': (255, 255, 255), 'title_stroke': (96, 54, 32), 'time': (239, 211, 118), 'dye': (250, 219, 140),
            'bonus': (255, 255, 255), 'bonus_stroke': (96, 54, 32)}
TEXT_XMAS = {'title': (255, 248, 231), 'title_stroke': (74, 8, 16), 'time': (255, 226, 140), 'dye': (255, 243, 214),
             'bonus': (255, 248, 231), 'bonus_stroke': (16, 52, 34)}

if __name__ == '__main__':
    a, b = compose(False), compose(True)
    sh = Image.new('RGB', (W * 2 + 60, H + 70), (235, 235, 235)); d = ImageDraw.Draw(sh)
    for i, (t, im) in enumerate((('现役黑五黑金（集卡册九宫格外框）', a), ('圣诞版（外框 983x2430→720x1780 + 7 件圣诞件，按显示尺寸）', b))):
        bg = Image.new('RGBA', (W, H), (60, 60, 70, 255)); bg.alpha_composite(im); sh.paste(bg.convert('RGB'), (20 + i * (W + 20), 60))
        d.text((20 + i * (W + 20), 15), t, fill='black', font=FS)
    sh.save(D + '/_对照图/整弹窗拼合预览_现役vs圣诞.jpg', quality=90)
    b.save(D + '/_对照图/整弹窗拼合预览_圣诞_720x1780.png')
    print('ok')
