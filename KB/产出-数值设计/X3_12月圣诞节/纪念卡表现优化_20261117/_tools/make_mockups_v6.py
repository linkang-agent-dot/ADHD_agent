# -*- coding: utf-8 -*-
"""纪念卡 v6：照球星卡的卡面工艺，在现有卡（111）上用图片还原。不搞印量分档，排名只靠编号 No.007。
工艺：①折射（背景彩虹、人物不折射）②烫金（卡名/签名/编号金属箔）③浮雕边框 ④异形切边 ⑤透明亚克力边 ⑥蚀刻细纹
人物蒙版：rembg(u2net) 从现有卡面抠出（不出新图）。
产出：效果图/v6_1_六种卡面工艺.png、v6_2_LV6vsLV7组合.png
"""
import os, math, sys
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageChops, ImageOps
import make_mockups as v1
import make_mockups_v4 as v4

OUT = v1.OUT
MASK = sys.argv[1] if len(sys.argv) > 1 else None
CW = 600


def base_card():
    c = v1.load(v1.F1)
    ch = int(CW * c.height / c.width)
    m = Image.open(MASK).convert('L').resize((CW, ch), Image.LANCZOS) if MASK else Image.new('L', (CW, ch), 0)
    return c.resize((CW, ch), Image.LANCZOS), m


def frame_mask(w, h):
    return v1.frame_mask(w, h, int(w * 0.035))


def rainbow(w, h, period=70, angle=(0.9, 0.6)):
    band = Image.new('RGB', (w, h)); px = band.load()
    for y in range(h):
        for x in range(w):
            t = (x * angle[0] + y * angle[1]) / period
            px[x, y] = (int(128 + 127 * math.sin(t)), int(128 + 127 * math.sin(t + 2.1)), int(128 + 127 * math.sin(t + 4.2)))
    return band


def foil_text(c, xy, text, fnt, gold=True):
    """烫金：文字做金属箔——竖向金色渐变 + 斜向高光带 + 暗描边 + 轻投影。"""
    w, h = c.size
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).text(xy, text, font=fnt, fill=255)
    grad = Image.new('RGB', (w, h)); gd = ImageDraw.Draw(grad)
    bb = m.getbbox() or (0, 0, w, h)
    for y in range(h):
        k = (y - bb[1]) / max(1, bb[3] - bb[1])
        col = (int(255 - 70 * k), int(225 - 95 * k), int(150 - 110 * k)) if gold else (int(240 - 60 * k),) * 3
        gd.line([(0, y), (w, y)], fill=col)
    spec = Image.new('L', (w, h), 0); sd = ImageDraw.Draw(spec)
    cx = (bb[0] + bb[2]) // 2
    sd.polygon([(cx - 40, bb[1] - 10), (cx + 10, bb[1] - 10), (cx - 20, bb[3] + 10), (cx - 70, bb[3] + 10)], fill=200)
    spec = spec.filter(ImageFilter.GaussianBlur(6))
    grad = Image.composite(Image.new('RGB', (w, h), (255, 252, 235)), grad, spec)
    shadow = m.filter(ImageFilter.GaussianBlur(3))
    c.paste((20, 10, 0), (2, 3), shadow.point(lambda v: v * 0.7))
    stroke = m.filter(ImageFilter.MaxFilter(3))
    c.paste((70, 40, 10), (0, 0), stroke)
    c.paste(grad, (0, 0), m)
    return c


def craft_refractor(c, m):
    bgmask = ImageOps.invert(m).point(lambda v: int(v * 0.55))
    holo = ImageChops.screen(c, ImageEnhance.Brightness(rainbow(*c.size)).enhance(0.55))
    return Image.composite(holo, c, bgmask)


def craft_emboss(c):
    w, h = c.size
    fm = frame_mask(w, h).filter(ImageFilter.MaxFilter(5))
    e = c.convert('L').filter(ImageFilter.EMBOSS)
    hl = e.point(lambda v: max(0, v - 128) * 2)
    sh = e.point(lambda v: max(0, 128 - v) * 2)
    out = c.copy()
    out.paste((255, 245, 210), (0, 0), ImageChops.multiply(hl, fm))
    out.paste((20, 10, 0), (0, 0), ImageChops.multiply(sh, fm))
    return out


def craft_diecut(c):
    """异形切边：顶边切成王冠形，四角切出圆缺。"""
    w, h = c.size
    a = Image.new('L', (w, h), 255); d = ImageDraw.Draw(a)
    n = 7; top = int(w * 0.09)
    pts = [(0, top)]
    for i in range(n):
        x0 = w * i / n; x1 = w * (i + 0.5) / n; x2 = w * (i + 1) / n
        pts += [(x0, top), (x1, top * 0.15 if i % 2 == 0 else top * 0.55), (x2, top)]
    pts += [(w, top), (w, 0), (0, 0)]
    d.polygon(pts, fill=0)
    r = int(w * 0.06)
    for cx, cy in [(0, h), (w, h)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=0)
    out = c.convert('RGBA'); out.putalpha(a)
    edge = a.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(3))
    out.paste((255, 215, 130, 255), (0, 0), edge)
    return out


def craft_acetate(c, page_bg):
    w, h = c.size
    t = int(w * 0.06)
    fm = v1.frame_mask(w, h, t)
    bgcrop = ImageOps.fit(page_bg, (w, h)).filter(ImageFilter.GaussianBlur(4))
    clear = Image.blend(bgcrop, Image.new('RGB', (w, h), (210, 235, 255)), 0.25)
    out = Image.composite(clear, c, fm.point(lambda v: int(v * 0.8)))
    d = ImageDraw.Draw(out)
    d.rectangle([1, 1, w - 2, h - 2], outline=(240, 250, 255), width=3)
    d.rectangle([t, t, w - t, h - t], outline=(255, 215, 130), width=3)
    return out


def craft_etched(c, m):
    w, h = c.size
    lines = Image.new('L', (w, h), 0); d = ImageDraw.Draw(lines)
    for k in range(-h, w, 7):
        d.line([(k, 0), (k + h, h)], fill=110, width=1)
    for k in range(0, w + h, 7):
        d.line([(k, 0), (k - h, h)], fill=70, width=1)
    area = ImageOps.invert(m).point(lambda v: int(v * 0.6))
    out = c.copy()
    out.paste((255, 225, 160), (0, 0), ImageChops.multiply(lines, area))
    return out


def stamp_all(c, number='No.007'):
    """所有 LV7 都烫：卡名、签名、编号（排名只靠编号）。"""
    c = c.convert('RGB')
    w, h = c.size
    foil_text(c, (int(w * 0.07), int(h * 0.045)), '金冠之下', v1.font(int(w * 0.07)))
    foil_text(c, (int(w * 0.42), int(h * 0.74)), 'Tiamat', v4.sfont(int(w * 0.12)))
    foil_text(c, (int(w * 0.5), int(h * 0.82)), 'To  Captain Lin', v4.sfont(int(w * 0.045)))
    foil_text(c, (int(w * 0.07), int(h * 0.865)), number, v1.font(int(w * 0.09)))
    return c


def label(img, title, sub, w):
    out = Image.new('RGB', (w, img.height + 130), (20, 15, 10))
    out.paste(img.convert('RGB'), ((w - img.width) // 2, 0), img if img.mode == 'RGBA' else None)
    d = ImageDraw.Draw(out)
    d.text((10, img.height + 12), title, font=v1.font(34), fill=(255, 215, 140))
    d.text((10, img.height + 62), sub, font=v1.font(24, False), fill=(220, 210, 190))
    return out


def main():
    c, m = base_card()
    page_bg = v1.bg_from(v1.load(v1.F1), 0.5)
    variants = [
        (stamp_all(c), '原卡 + 烫金编号', '只把卡名/签名/No.007 改成烫金箔'),
        (stamp_all(craft_refractor(c, m)), '① 折射', '背景彩虹折光、人物不折，随手机倾斜流动'),
        (craft_emboss(stamp_all(c)), '② 浮雕边框', '边框立体压纹，光从左上打'),
        (craft_diecut(stamp_all(c)), '③ 异形切边', '顶边切成王冠、下角圆缺'),
        (craft_acetate(stamp_all(c), page_bg), '④ 透明亚克力边', '边框透明，能看到卡后背景'),
        (craft_etched(stamp_all(c), m), '⑤ 蚀刻细纹', '背景和边框压一层细网纹，近看有质感'),
    ]
    tiles = [label(v, t, s, CW + 20) for v, t, s in variants]
    cols = 3; gap = 20
    tw, th = tiles[0].width, tiles[0].height
    out = Image.new('RGB', (cols * (tw + gap) + gap, 2 * (th + gap) + gap + 70), (20, 15, 10))
    ImageDraw.Draw(out).text((gap, 14), '球星卡卡面工艺 → 在现有卡上还原（排名只靠 No.007 编号）', font=v1.font(40), fill=(255, 228, 170))
    for i, t in enumerate(tiles):
        out.paste(t, (gap + (i % cols) * (tw + gap), 70 + gap + (i // cols) * (th + gap)))
    p = os.path.join(OUT, 'v6_1_六种卡面工艺.png'); out.save(p); print('saved', p, out.size)

    # 推荐组合：折射 + 浮雕 + 烫金编号（LV6 原卡对比）
    lv6 = c.copy()
    lv7 = craft_emboss(stamp_all(craft_refractor(c, m)))
    a = label(lv6, 'LV6：现有卡', '平印，无工艺', CW + 20)
    b = label(lv7, 'LV7：折射 + 浮雕边框 + 烫金编号签名', '在现有卡上加工，不重画卡面', CW + 20)
    out = Image.new('RGB', (a.width * 2 + 60, a.height + 40), (20, 15, 10))
    out.paste(a, (20, 20)); out.paste(b, (a.width + 40, 20))
    p = os.path.join(OUT, 'v6_2_LV6vsLV7组合.png'); out.save(p); print('saved', p, out.size)


if __name__ == '__main__':
    main()
