"""俱乐部互动 QTE 界面效果图（真组件拼装，不做 AI 重绘）。
画布 = Root/Cg 层，设计分辨率 1080×1920 下为 1080×1713；底图 = 原图边框 + 层视频帧（按 HeroClubInteractFrameInset 内缩）。
提示组件全部取自现役图：finger / xjbd_q01 / img_cm_guide_arrow / img_bg_circle / img_hero_chat_bubble_rect。
"""
import math
import os
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(HERE, '..', 'frame')
CW, CH = 1080, 1713
INSET = (0.04, 0.0975, 0.04, 0.0675)
FONT = 'C:/Windows/Fonts/msyhbd.ttc'
FONT_R = 'C:/Windows/Fonts/msyh.ttc'


def src(n):
    return Image.open(os.path.join(HERE, 'src', n)).convert('RGBA')


def cover(img, w, h):
    s = max(w / img.width, h / img.height)
    r = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x, y = (r.width - w) // 2, (r.height - h) // 2
    return r.crop((x, y, x + w, y + h))


def base(video_png):
    cg = Image.new('RGBA', (CW, CH), (0, 0, 0, 255))
    l, t, r, b = INSET
    x0, y0, x1, y1 = round(l * CW), round(t * CH), round((1 - r) * CW), round((1 - b) * CH)
    cg.paste(cover(Image.open(video_png).convert('RGBA'), x1 - x0, y1 - y0), (x0, y0))
    frame = Image.open(os.path.join(FR, 'orig', 'img_heroclub_elina_104703_interact_frame_bg.png')).convert('RGBA')
    cg.alpha_composite(frame.resize((CW, CH), Image.LANCZOS))
    return cg, (x0, y0, x1, y1)


def tint(img, rgb, alpha=1.0):
    a = img.split()[3].point(lambda v: int(v * alpha))
    out = Image.new('RGBA', img.size, rgb + (0,))
    out.putalpha(a)
    return out


def paste_c(dst, img, cx, cy):
    dst.alpha_composite(img, (round(cx - img.width / 2), round(cy - img.height / 2)))


def text(dst, xy, s, size, fill, outline=None, ow=3, anchor='mm', bold=True):
    d = ImageDraw.Draw(dst)
    f = ImageFont.truetype(FONT if bold else FONT_R, size)
    if outline:
        d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=ow, stroke_fill=outline)
    else:
        d.text(xy, s, font=f, fill=fill, anchor=anchor)


def nine(img, w, h, b):
    out = Image.new('RGBA', (w, h))
    sw, sh = img.size
    xs, ys = [0, b, sw - b, sw], [0, b, sh - b, sh]
    xd, yd = [0, b, w - b, w], [0, b, h - b, h]
    for i in range(3):
        for j in range(3):
            p = img.crop((xs[i], ys[j], xs[i + 1], ys[j + 1])).resize((xd[i + 1] - xd[i], yd[j + 1] - yd[j]), Image.LANCZOS)
            out.paste(p, (xd[i], yd[j]))
    return out


def radial(img, frac):
    """Image.Type=Filled / Radial360，顶部起顺时针。"""
    m = Image.new('L', img.size, 0)
    ImageDraw.Draw(m).pieslice((-4, -4, img.width + 4, img.height + 4), -90, -90 + 360 * frac, fill=255)
    out = img.copy()
    out.putalpha(ImageChops.multiply(img.split()[3], m))
    return out


def hint_text(dst, cx, cy, s):
    # 样式取俱乐部现役 LoadingTip/Txt：32 号 #F4E2C6 + 描边 #35160D(3,-3)；这里放大到 40 便于在 CG 上读
    text(dst, (cx, cy), s, 40, (0xF4, 0xE2, 0xC6), (0x35, 0x16, 0x0D), 4)


def ring_tap(dst, cx, cy):
    paste_c(dst, src('xjbd_q01.png').resize((184, 184), Image.LANCZOS), cx, cy)   # ContGuideClick/img 184×184


def finger(dst, cx, cy, scale=0.8):
    f = src('finger.png')
    f = f.resize((round(f.width * scale), round(f.height * scale)), Image.LANCZOS)
    dst.alpha_composite(f, (round(cx - f.width * 0.22), round(cy - f.height * 0.06)))  # 指尖对准 (cx, cy)


def state_tap(cg, area, pos):
    x0, y0, x1, y1 = area
    cx, cy = x0 + pos[0] * (x1 - x0), y0 + pos[1] * (y1 - y0)
    ring_tap(cg, cx, cy)
    finger(cg, cx, cy)
    hint_text(cg, cx, cy + 150, '轻点')


def state_hold(cg, area, pos, frac):
    x0, y0, x1, y1 = area
    cx, cy = x0 + pos[0] * (x1 - x0), y0 + pos[1] * (y1 - y0)
    circle = src('img_bg_circle.png')
    # 结构照检疫 TemperatureProgress：152 底(#442616) + 152 Radial360 填充(#48DEA3) + 130 中心盖片
    paste_c(cg, tint(circle.resize((176, 176), Image.LANCZOS), (0x44, 0x26, 0x16), 0.9), cx, cy)
    paste_c(cg, radial(tint(circle.resize((176, 176), Image.LANCZOS), (0x48, 0xDE, 0xA3)), frac), cx, cy)
    paste_c(cg, tint(circle.resize((140, 140), Image.LANCZOS), (0x2A, 0x18, 0x10), 0.95), cx, cy)
    paste_c(cg, src('xjbd_q01.png').resize((120, 120), Image.LANCZOS), cx, cy)
    finger(cg, cx, cy)
    hint_text(cg, cx, cy + 150, '按住')


def state_swipe(cg, area, pos, direction, dist):
    x0, y0, x1, y1 = area
    cx, cy = x0 + pos[0] * (x1 - x0), y0 + pos[1] * (y1 - y0)
    dx, dy = direction                      # 屏幕坐标：x 右、y 上
    length = dist * (y1 - y0)
    ex, ey = cx + dx * length, cy - dy * length
    ring_tap(cg, cx, cy)
    finger(cg, cx, cy)
    # 单枚箭头：长度 = json 的 dist（画面高度比例），从圈外沿指向终点；画在手指之上，方向一眼可读
    alen = max(120, round(length))
    arrow = src('img_cm_guide_arrow.png').resize((alen, 120), Image.LANCZOS)    # 原图朝右
    arrow = arrow.rotate(math.degrees(math.atan2(dy, dx)), resample=Image.BICUBIC, expand=True)
    off = 70 + alen / 2
    paste_c(cg, arrow, cx + dx * off, cy - dy * off)
    hint_text(cg, cx + (-200 if dx == 0 else 0), cy - dy * off + (0 if dx == 0 else 110), '向下滑动' if dy < 0 else '滑动')


def subtitle(cg, area, name, line):
    x0, y0, x1, y1 = area
    cx, y = (x0 + x1) / 2, y1 - 250
    # 无底条：沿用 VideoRoot/SubtitlesText 的「白字 + 黑描边、底部居中」；说话人名借 UINpcDialogue txt_name 色 #F9E9C1
    shade = Image.new('RGBA', cg.size, (0, 0, 0, 0))
    ImageDraw.Draw(shade).rectangle((x0, y - 90, x1, y + 80), fill=(0, 0, 0, 110))
    cg.alpha_composite(shade.filter(ImageFilter.GaussianBlur(40)))
    text(cg, (cx, y - 48), name, 34, (0xF9, 0xE9, 0xC1), (0x30, 0x1A, 0x08), 3)
    text(cg, (cx, y + 10), line, 44, (255, 255, 255), (0, 0, 0), 3, bold=False)


def reply(cg, area, s):
    x0, y0, x1, y1 = area
    w, h = 560, 96
    b = nine(src('img_hero_chat_bubble_rect.png'), w, h, 40)                   # UIHeroChat BubbleMe 同图九宫格
    x, y = x1 - w - 30, y1 - 150
    cg.alpha_composite(b, (x, y))
    text(cg, (x + w / 2, y + h / 2 - 2), s, 34, (0x49, 0x30, 0x15), bold=False)   # TextMsg 34 号 #493015


def panel(title, fn):
    cg, area = base(os.path.join(FR, 'elina_f.png'))
    fn(cg, area)
    out = Image.new('RGB', (CW, CH + 90), (28, 24, 40))
    d = ImageDraw.Draw(out)
    d.text((CW / 2, 45), title, font=ImageFont.truetype(FONT, 44), fill=(255, 230, 150), anchor='mm')
    out.paste(cg.convert('RGB'), (0, 90))
    return out


def main(out_path):
    panels = [
        panel('① 点击', lambda cg, a: state_tap(cg, a, (0.62, 0.36))),
        panel('② 长按（进度环 60%）', lambda cg, a: state_hold(cg, a, (0.50, 0.47), 0.6)),
        panel('③ 滑动 · dir=down', lambda cg, a: state_swipe(cg, a, (0.40, 0.30), (0, -1), 0.12)),
        panel('④ 定格等待整体：字幕 + 玩家回应 + 提示', lambda cg, a: (
            subtitle(cg, a, '艾琳娜', '月光落在这里的时候，我只想让你看见。'),
            reply(cg, a, '我一直在看着你。'),
            state_tap(cg, a, (0.62, 0.36)))),
    ]
    s = 0.5
    ps = [p.resize((round(p.width * s), round(p.height * s)), Image.LANCZOS) for p in panels]
    pad = 16
    sheet = Image.new('RGB', (pad + len(ps) * (ps[0].width + pad), ps[0].height + pad * 2 + 150), (28, 24, 40))
    for i, p in enumerate(ps):
        sheet.paste(p, (pad + i * (p.width + pad), pad))
    d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(FONT_R, 22)
    notes = [
        '组件来源（全部现役图，未新画）：手指 = Quarantine/finger.png ｜ 点击圈 = Quarantine/xjbd_q01.png ｜ 方向箭头 = Common/img_cm_guide_arrow.png（按 json 的 dir 旋转）',
        '长按环 = HUDMap/img_bg_circle.png，结构照检疫体温枪进度（底 #442616 + Radial360 填充 #48DEA3 + 中心盖片）｜ 玩家回应 = Club/images/img_hero_chat_bubble_rect.png 九宫格（聊天界面玩家气泡同图）',
        '字幕：无底条，白字黑描边、底部居中（沿用视频字幕节点样式），说话人名用对话界面名字色 #F9E9C1 ｜ 提示文字：俱乐部现役描边字样式 #F4E2C6 / 描边 #35160D',
        '底图 = 艾琳娜 104703 层视频帧 + 原图边框（已按内缩表收进边框）。字体为示意，实机用游戏字体；手指 / 圈 / 箭头实机带现役循环动画（guide_click / guide_quan）。',
    ]
    for i, n in enumerate(notes):
        d.text((pad, ps[0].height + pad * 2 + 8 + i * 34), n, font=f, fill=(210, 205, 225))
    sheet.save(out_path)
    for i, p in enumerate(panels):
        p.save(out_path.replace('.png', f'_{i + 1}.png'))
    print(sheet.size)


if __name__ == '__main__':
    main(sys.argv[1])
