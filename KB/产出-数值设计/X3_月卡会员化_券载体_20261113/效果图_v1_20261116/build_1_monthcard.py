"""图1 超值月卡 30001 卡面 + 节日新增月卡权益条（三态）。
底图=用户 11-13 现役超值月卡截图；新条=照抄同卡面「解锁权益:」标签 + 权益框的现役样式，插在权益框与 $9.99 按钮之间（用户 11-16 定）。"""
from mk import *

BASE = REF / 'base_monthcard_user.png'
CUT = 840          # 权益框底(830)与按钮顶(873)之间切开
H = 205            # 插入高度


def clean_panel(src, w, h):
    """现役权益框去掉文字：用框内无字的竖条横向平铺，保留左右边。"""
    p = src.crop((95, 655, 913, 830)).copy()
    tile_cols(p, (640, 660), (14, 0, p.width - 14, p.height))
    return p.resize((w, h), Image.LANCZOS)


def build(state):
    src = load(BASE)
    W = src.width
    img = Image.new('RGBA', (W, src.height + H))
    img.paste(src.crop((0, 0, W, CUT)), (0, 0))
    img.paste(src.crop((0, CUT, W, src.height)), (0, CUT + H))
    # 插入段底：卡面羊皮纸横条竖向平铺（含左右金边）
    band = src.crop((0, 842, W, 866))
    y = CUT
    while y < CUT + H:
        img.paste(band, (0, y))
        y += band.height
    # 标签：复制「解锁权益:」标签条，去字后写新标题
    lab = src.crop((60, 606, 420, 652)).copy()
    inpaint(lab, (20, 0, 175, 42), 'light', thr=200, dil=5)
    # 边缘渐隐，避免拼接色差（右 120px、上下 8px）
    m = Image.new('L', lab.size, 255)
    md = ImageDraw.Draw(m)
    for i in range(120):
        md.line((lab.width - 120 + i, 0, lab.width - 120 + i, lab.height), fill=int(255 * (1 - i / 120)))
    for i in range(8):
        a = int(255 * i / 8)
        md.line((0, i, lab.width, i), fill=min(a, 255))
        md.line((0, lab.height - 1 - i, lab.width, lab.height - 1 - i), fill=min(a, 255))
    from PIL import ImageChops
    lab.putalpha(ImageChops.multiply(lab.getchannel('A'), m))
    img.alpha_composite(lab, (60, CUT + 10))
    text(img, (88, CUT + 31), '圣诞新增月卡权益:', 30, (255, 246, 225), 3, (95, 60, 30), 'lm')
    # 权益框（去字）
    py = CUT + 58
    pw, ph = 818, 132
    img.alpha_composite(clean_panel(src, pw, ph), (95, py))
    if state != 'idle':   # 高亮=金色描边（用户定：专区开启时这条高亮带倒计时）
        d = ImageDraw.Draw(img)
        for i, a in enumerate((230, 160, 90)):
            d.rounded_rectangle((95 - i * 2, py - i * 2, 95 + pw + i * 2, py + ph + i * 2), 10,
                                outline=(255, 205, 60, a), width=3)
    # 券图标：沿用现役黑五省省券图（圣诞版券图待美术）
    paste(img, COUPON, (112, py + 10), (112, 112))
    tx = 240
    if state == 'idle':
        text(img, (tx, py + 40), '圣诞期间不定时掉落「惊喜券」', 30, BROWN, 0, anchor='lm')
        text(img, (tx, py + 88), '领券后指定礼包限时折扣', 26, (110, 80, 50), 0, anchor='lm')
    elif state == 'card':
        text(img, (tx, py + 40), '圣诞惊喜进行中！', 31, BROWN, 0, anchor='lm')
        rich(img, (tx, py + 74), [('折扣专区剩余 ', (110, 80, 50)), ('1D 23:59:59', RED)], 26, bold=True)
        gold_btn(img, (800, py + ph // 2), 170, 72, '去使用')
        red_dot(img, (95 + pw - 6, py + 6), 17)
    else:  # nocard
        text(img, (tx, py + 40), '圣诞惊喜进行中，开卡立即领取', 30, BROWN, 0, anchor='lm')
        rich(img, (tx, py + 74), [('剩余 ', (110, 80, 50)), ('1D 23:59:59', RED)], 26, bold=True)
        gold_btn(img, (800, py + ph // 2), 170, 72, '去看看')
        red_dot(img, (95 + pw - 6, py + 6), 17)
    return img


if __name__ == '__main__':
    for s, n in (('idle', '1a_月卡卡面_节日期间_未开窗口'), ('card', '1b_月卡卡面_窗口期_持卡'), ('nocard', '1c_月卡卡面_窗口期_没卡')):
        print(save(build(s), n))
