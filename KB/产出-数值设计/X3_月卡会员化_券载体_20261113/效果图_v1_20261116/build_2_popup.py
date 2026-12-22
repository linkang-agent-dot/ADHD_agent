"""图2 v2 圣诞惊喜弹窗（礼包=已定礼包池 v0.2 里的真实礼包，折后价按已定阶梯）：2a 持卡·领取前 / 2b 持卡·领取后（开卡后补发同此图）/ 2c 没卡。
弹窗框=黑五多倍券引导弹窗（用户 11-09 认可的现役通用羊皮纸框 + 现役关闭键 + 现役金/浅金按钮），去字后加高；
背景=MuMu 现役主城截图（繁中测试包）模糊压暗。"""
from mk import *

POP = REF / 'base_popup_FINAL13.png'
BG = REF / 'ref_main_city.png'
TB = (70, 688, 1082, 1310)          # 弹窗框在 FINAL13 原图里的范围
TITLE_C = (105, 72, 40)            # 标题色取自原弹窗
TXT = (96, 64, 36)


def frame(body_h):
    src = load(POP).crop(TB)
    btn_gold = src.crop((65, 440, 492, 576)).copy()
    btn_lite = src.crop((520, 440, 948, 576)).copy()
    inpaint(btn_gold, (70, 25, 360, 115), 'dark', thr=150, dil=7)
    inpaint(btn_lite, (70, 25, 360, 115), 'dark', thr=150, dil=7)
    tile_rows(src, (127, 135), (24, 40, 850, 127))          # 抹标题（避开右上关闭键）
    top = src.crop((0, 0, src.width, 178))
    band = src.crop((0, 158, src.width, 176))
    bottom = src.crop((0, 588, src.width, src.height))
    h = 178 + body_h + bottom.height
    f_ = Image.new('RGBA', (src.width, h), (0, 0, 0, 0))
    f_.alpha_composite(top, (0, 0))
    y = 178
    while y < 178 + body_h:
        f_.alpha_composite(band.crop((0, 0, band.width, min(band.height, 178 + body_h - y))), (0, y))
        y += band.height
    f_.alpha_composite(bottom, (0, 178 + body_h))
    return f_, feather(btn_gold, 8), feather(btn_lite, 8)


def btn(img, b, center, w, label, color=(255, 255, 255), stroke=(140, 85, 10)):
    h = round(b.height * w / b.width)
    paste(img, b, (center[0] - w // 2, center[1] - h // 2), (w, h))
    text(img, center, label, int(h * 0.36), color, 3 if color == (255, 255, 255) else 0, stroke, 'mm')


def pack_rows(img, x0, y0, w):
    """本批可折扣礼包（示例：黑五第三周那三块）；每行=现役道具格 + 名称 + 划线原价→折后价。"""
    rows = [(AS / 'icon_Monopoly_compass_1.png', '航海罗盘礼包（连锁）', 4.99),
            (AS / 'icon_Monopoly_compass_1.png', '航海珍宝罐（存钱罐）', 19.99),
            (AS / 'icon_Monopoly_compass_1.png', '航海珍宝罐 · 第2档', 49.99)]
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for i in range(len(rows)):
        y = y0 + i * 118
        d.rounded_rectangle((x0, y, x0 + w, y + 106), 12, fill=(120, 80, 40, 38))
    img.alpha_composite(ov)
    for i, (ic, name, p) in enumerate(rows):
        y = y0 + i * 118
        item_tile(img, ic, (x0 + 12, y + 8), '', 90)
        text(img, (x0 + 118, y + 34), name, 32, TXT, 0, anchor='lm')
        np_, off = TIER[p]
        text(img, (x0 + 118, y + 76), f'{off}% OFF', 26, RED, 0, anchor='lm')
        strike(img, (x0 + w - 222, y + 53), f'${p}', 30, (150, 120, 90), 0, anchor='mm', line=(200, 40, 30))
        text(img, (x0 + w - 160, y + 53), '→', 30, TXT, 0, anchor='mm')
        text(img, (x0 + w - 74, y + 53), f'${np_}', 36, (30, 140, 40), 0, anchor='mm')


def build(state):
    bg = load(BG).filter(ImageFilter.GaussianBlur(10))
    bg.alpha_composite(Image.new('RGBA', bg.size, (0, 0, 0, 130)))
    body = {'closed': 640, 'claimed': 880, 'nocard': 720}[state]
    fr, bg_, bl_ = frame(body)
    cx = fr.width // 2
    if state == 'closed':
        text(fr, (cx, 92), '圣诞惊喜', 64, TITLE_C, 0, anchor='mm')
        text(fr, (cx, 215), '超值月卡会员专属', 34, TXT, 0, anchor='mm')
        paste(fr, AS / 'common_icon_pack.png', (cx, 420), (300, 300), center=True)
        text(fr, (cx, 610), '点开礼盒，领取本次惊喜', 34, TXT, 0, anchor='mm')
        btn(fr, bg_, (cx, 712), 420, '领取')
    elif state == 'claimed':
        text(fr, (cx, 92), '圣诞惊喜', 64, TITLE_C, 0, anchor='mm')
        item_tile(fr, COUPON, (cx - 75, 195), 'x1', 150)
        rich(fr, (cx, 385), [('获得 ', TXT), ('圣诞惊喜券 ×1', RED)], 34, center=True)
        text(fr, (cx, 432), '以下礼包可用券折扣购买（每张券用 1 次）', 26, (130, 100, 70), 0, anchor='mm')
        pack_rows(fr, 90, 465, fr.width - 180)
        rich(fr, (cx, 838), [('有效期 ', TXT), ('1D 23:59:59', RED)], 28, center=True)
        pending(fr, (cx + 150, 818), '有效期待定')
        btn(fr, bg_, (cx, 958), 420, '去使用')
    else:
        text(fr, (cx, 92), '会员惊喜到了', 64, TITLE_C, 0, anchor='mm')
        text(fr, (cx, 220), '开通超值月卡，立即领取本次惊喜券', 32, TXT, 0, anchor='mm')
        text(fr, (cx, 268), '以下礼包可用券折扣购买', 26, (130, 100, 70), 0, anchor='mm')
        pack_rows(fr, 90, 300, fr.width - 180)
        rich(fr, (cx, 680), [('剩余 ', TXT), ('1D 23:59:59', RED)], 28, center=True)
        btn(fr, bg_, (cx, 790), 480, '开通月卡，立即领券')
    pending(fr, (60, 150), '示例=大富翁期这批（罗盘连锁+存钱罐）；每批对应池里哪块待定', 20)
    s = 840 / fr.width
    fr = fr.resize((840, round(fr.height * s)), Image.LANCZOS)
    bg.alpha_composite(fr, ((bg.width - fr.width) // 2, (bg.height - fr.height) // 2))
    return bg


if __name__ == '__main__':
    for s, n in (('closed', '2a_惊喜弹窗_持卡_领取前'), ('claimed', '2b_惊喜弹窗_持卡_领取后'), ('nocard', '2c_惊喜弹窗_没卡')):
        print(save(build(s), n))
