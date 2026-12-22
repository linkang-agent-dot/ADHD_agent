"""v3 图4 原礼包上的折扣显示 + 「使用折扣券」复选框（用户 11-16 定：买东西时加打折复选框；照 SS：默认勾选，持券不勾二次确认）。
「xx% OFF」= 替换礼包右上角现役 ROI 角标；勾选时按钮里划线原价 → 新价格（现役 UIBtnPurchase Allowance 显示），不勾显示原价。
底图=11-16 MuMu 现役实机截图（繁中测试包）：航海罗盘礼包(连锁) / 航海珍宝罐(存钱罐)。"""
from mk import *
import build_2_popup as P2


def price_in_btn(img, rect, old, new):
    """勾选用券：按钮里上=划线原价(小)、下=新价(大)。"""
    x0, y0, x1, y1 = rect
    inpaint(img, (x0 + 10, y0 + 6, x1 - 10, y1 - 6), 'all', radius=9)
    h = y1 - y0
    cx = (x0 + x1) // 2
    strike(img, (cx, y0 + h * 0.3), old, int(h * 0.3), WHITE, 2, (120, 70, 0))
    text(img, (cx, y0 + h * 0.68), new, int(h * 0.46), WHITE, 3, (110, 65, 0), 'mm')


def points(img, rect, at, val, size, col):
    inpaint(img, rect, 'dark', thr=140, dil=5)
    text(img, at, val, size, col, 0, anchor='lm', bold=False)


def build(kind, on=True):
    if kind == 'compass':
        img = load(REF / 'ref_compass_chain.png')
        inpaint(img, (715, 708, 860, 850), 'red', dil=9, radius=9)       # 抹原「700%」章
        img.alpha_composite(roi_seal(seal_lines(20, False), 100), (752, 700))
        if on:
            price_in_btn(img, (640, 848, 795, 903), '$4.99', '$3.99')
            points(img, (712, 915, 770, 950), (716, 932), '40', 26, (95, 75, 60))   # 积分按实付价
        coupon_check(img, (717, 823), on, 1, 20)
    else:
        img = load(REF / 'ref_piggy.png')
        if on:
            price_in_btn(img, (226, 1347, 676, 1446), '$19.99', '$14.99')
            points(img, (440, 1440, 500, 1470), (444, 1455), '150', 24, (95, 95, 95))
        coupon_check(img, (451, 1318), on, 1, 24)
        img.alpha_composite(roi_seal(seal_lines(25, False), 100), (606, 1296))  # 用户 11-16 定：按钮右上角
    return img


def confirm(bg):
    """持券不勾、点购买 → 二次确认（照 SS event_iap_discount_noitem）。框/按钮=现役羊皮纸弹窗件。"""
    bg = bg.filter(ImageFilter.GaussianBlur(6))
    bg.alpha_composite(Image.new('RGBA', bg.size, (0, 0, 0, 120)))
    fr, bgold, blite = P2.frame(330)
    cx = fr.width // 2
    text(fr, (cx, 92), '提示', 60, P2.TITLE_C, 0, anchor='mm')
    text(fr, (cx, 235), '您有可用的折扣券，使用可降低价格', 34, P2.TXT, 0, anchor='mm')
    text(fr, (cx, 290), '确认不使用折扣券，按原价购买吗？', 34, P2.TXT, 0, anchor='mm')
    rich(fr, (cx, 345), [('$4.99', (150, 120, 90)), ('  →  使用折扣券 ', P2.TXT), ('$3.99', (30, 140, 40))], 30, center=True)
    P2.btn(fr, bgold, (cx - 225, 440), 400, '使用折扣券')
    P2.btn(fr, blite, (cx + 225, 440), 400, '原价购买', (110, 70, 30), (0, 0, 0))
    s = 820 / fr.width
    fr = fr.resize((820, round(fr.height * s)), Image.LANCZOS)
    bg.alpha_composite(fr, ((bg.width - fr.width) // 2, (bg.height - fr.height) // 2))
    return bg


if __name__ == '__main__':
    a = build('compass', True)
    b = build('compass', False)
    print(save(a, '4a_原礼包_罗盘连锁_勾选用券'))
    print(save(b, '4b_原礼包_罗盘连锁_不勾选'))
    print(save(confirm(b), '4c_原礼包_不勾选点购买_二次确认'))
    print(save(build('piggy', True), '4d_原礼包_存钱罐_勾选用券'))
