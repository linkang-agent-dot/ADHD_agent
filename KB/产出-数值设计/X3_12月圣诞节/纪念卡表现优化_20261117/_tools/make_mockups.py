# -*- coding: utf-8 -*-
"""纪念卡表现优化 离线效果图（只用现有资源拼，不出新图）。
素材：海妖卡111「金冠之下」FINAL（face1/face2/memory1/memory2/face1 动态视频首帧）。
产出：效果图/01_现役卡vs更高一级.png、02_飞出视频关键帧.png、03_等级链LV1-LV7.png
用法：python -X utf8 make_mockups.py
"""
import os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, '效果图')
SRC = r'C:\ADHD_agent\KB\产出-本地化与美术\X3\海妖拼图纪念卡_20261030'
F1 = os.path.join(SRC, r'第一面_v5_窗边小憩\FINAL\img_memorial_card_111_face1.png')
F2 = os.path.join(SRC, r'私密与剧情_v3_窗边\FINAL\img_memorial_card_111_face2.png')
M1 = os.path.join(SRC, r'私密与剧情_v3_窗边\FINAL\img_memorial_card_111_memory1.png')
M2 = os.path.join(SRC, r'私密与剧情_v3_窗边\FINAL\img_memorial_card_111_memory2.png')
V1 = os.path.join(SRC, r'第一面_v5_窗边小憩\FINAL\video_memorial_card_111_face1.mp4')
FONT = r'C:\Windows\Fonts\msyhbd.ttc'
FONT_L = r'C:\Windows\Fonts\msyh.ttc'
W, H = 1080, 1920


def font(sz, bold=True):
    return ImageFont.truetype(FONT if bold else FONT_L, sz)


def load(p):
    return Image.open(p).convert('RGB')


def video_frame(path, t):
    tmp = os.path.join(tempfile.gettempdir(), 'mc_vf_%s.png' % str(t).replace('.', '_'))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', path, '-frames:v', '1', tmp], check=True)
    return load(tmp)


def cover(im, w, h):
    return ImageOps.fit(im, (w, h), Image.LANCZOS)


def bg_from(im, dark=0.35, blur=28):
    b = cover(im, W, H).filter(ImageFilter.GaussianBlur(blur))
    return ImageEnhance.Brightness(b).enhance(dark)


def text_c(d, xy, s, f, fill=(255, 240, 210), stroke=3):
    x, y = xy
    bb = d.textbbox((0, 0), s, font=f, stroke_width=stroke)
    d.text((x - (bb[2] - bb[0]) // 2, y), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=(20, 12, 6))


def frame_mask(w, h, t):
    m = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(m)
    d.rectangle([0, 0, w - 1, h - 1], fill=255)
    d.rectangle([t, t, w - 1 - t, h - 1 - t], fill=0)
    return m


def tier3_card(card):
    """更高一级占位：把卡面自带的金框染成红金并加外发光。仅示意框的位置和层级差，正式框由美术出。"""
    w, h = card.size
    t = int(w * 0.035)
    m = frame_mask(w, h, t)
    rr, gg, bb = card.split()
    red = Image.merge('RGB', (ImageEnhance.Brightness(rr).enhance(1.25).point(lambda v: min(255, v + 40)),
                              gg.point(lambda v: int(v * 0.45)), bb.point(lambda v: int(v * 0.5))))
    out = card.copy()
    out.paste(red, (0, 0), m)
    return out


def glow(card, color, radius=40, pad=60):
    w, h = card.size
    base = Image.new('RGBA', (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    g = Image.new('RGBA', base.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).rectangle([pad - 8, pad - 8, pad + w + 8, pad + h + 8], fill=color + (230,))
    g = g.filter(ImageFilter.GaussianBlur(radius))
    base.alpha_composite(g)
    base.paste(card, (pad, pad))
    return base


def badge(d, x, y, s, fill):
    f = font(40)
    bb = d.textbbox((0, 0), s, font=f)
    w = bb[2] - bb[0] + 40
    d.rounded_rectangle([x, y, x + w, y + 64], 18, fill=fill, outline=(255, 230, 160), width=3)
    d.text((x + 20, y + 6), s, font=f, fill=(255, 255, 255))


def note(d, y, lines, size=34):
    f = font(size, bold=False)
    for i, s in enumerate(lines):
        text_c(d, (W // 2, y + i * (size + 14)), s, f, fill=(235, 225, 205), stroke=2)


def detail_page(card, lv_text, lv_color, title, extra_glow=None, card_scale=1.0, btn='升级'):
    """简化的详情页：模糊背景 + 卡 + 等级 + 按钮行（只表现位置，不是正式 UI）。"""
    canvas = bg_from(card).convert('RGBA')
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 0, W, 110], fill=(40, 26, 14, 235))
    d.text((36, 26), '纪念卡册', font=font(48), fill=(255, 228, 170))
    cw = int(760 * card_scale)
    ch = int(cw * card.height / card.width)
    c = card.resize((cw, ch), Image.LANCZOS)
    if extra_glow:
        g = glow(c, extra_glow)
        canvas.alpha_composite(g, ((W - g.width) // 2, 170 - 60 + int((1 - card_scale) * 300)))
    else:
        canvas.paste(c, ((W - cw) // 2, 170 + int((1 - card_scale) * 300)))
    d = ImageDraw.Draw(canvas)
    badge(d, (W + cw) // 2 - 230, 170 + ch - 110 + int((1 - card_scale) * 300), lv_text, lv_color)
    text_c(d, (W // 2, 1340), title, font(54))
    d.rounded_rectangle([340, 1480, 740, 1580], 30, fill=(40, 120, 200), outline=(200, 230, 255), width=4)
    text_c(d, (W // 2, 1498), btn, font(52), fill=(255, 255, 255))
    return canvas


def panel_title(img, s, sub=None):
    d = ImageDraw.Draw(img)
    d.rectangle([0, H - 210, W, H], fill=(0, 0, 0, 200))
    text_c(d, (W // 2, H - 190), s, font(50), fill=(255, 220, 140))
    if sub:
        text_c(d, (W // 2, H - 118), sub, font(34, False), fill=(230, 230, 230), stroke=2)
    return img


def strip(panels, path, gap=24, scale=0.5):
    ps = [p.convert('RGB').resize((int(W * scale), int(H * scale)), Image.LANCZOS) for p in panels]
    out = Image.new('RGB', (sum(p.width for p in ps) + gap * (len(ps) + 1), ps[0].height + gap * 2), (18, 14, 10))
    x = gap
    for p in ps:
        out.paste(p, (x, gap)); x += p.width + gap
    out.save(path)
    print('saved', path, out.size)


def main():
    os.makedirs(OUT, exist_ok=True)
    f1, f2, m1, m2 = load(F1), load(F2), load(M1), load(M2)
    t3 = tier3_card(f1)

    # 01 现役卡 vs 更高一级
    a = detail_page(f1, '等级 6 · 满级', (150, 110, 30), '现役：金卡（T2）满 6 级', btn='已满级')
    b = detail_page(t3, '等级 7 · 珍藏', (170, 30, 40), '更高一级：LV7「珍藏影像」', extra_glow=(255, 70, 50), btn='珍藏影像')
    panel_title(a, '① 现役卡（T2 金框，6 级）', '框画在卡图里；客户端没有品质字段')
    panel_title(b, '② 更高一级（示意：红金框 + 外发光 + LV7）', '框由美术在卡图里重画；本图为程序染色占位')
    strip([a, b], os.path.join(OUT, '01_现役卡vs更高一级.png'), scale=0.6)

    # 02 飞出视频关键帧（K1~K6）
    k1 = panel_title(detail_page(t3, '等级 7', (170, 30, 40), '点「珍藏影像」/ 升到 LV7', btn='珍藏影像'), 'K1 0.0s 详情页静态卡', '卡面不动，按钮触发')
    k2 = panel_title(detail_page(t3, '等级 7', (170, 30, 40), '', extra_glow=(255, 200, 120), card_scale=1.08, btn='珍藏影像'),
                     'K2 0.0–0.4s 卡框亮起、卡片轻微放大', 'DOTween：scale 1→1.08 + 外发光')
    # K3：卡框留在原位，卡内画面冲出框外（用 face1 动态首帧放大示意）
    k3 = bg_from(t3, 0.25).convert('RGBA')
    big = cover(m1, int(W * 0.92), int(H * 0.80))   # 无框画面放大、超出卡框
    k3.paste(big, ((W - big.width) // 2, 110))
    cw = 760; ch = int(cw * t3.height / t3.width)
    fr = t3.resize((cw, ch)).convert('RGBA')
    fm = frame_mask(cw, ch, int(cw * 0.035)).point(lambda v: int(v * 0.6))  # 框留原位、半透明淡出
    fr.putalpha(fm)
    k3.alpha_composite(fr, ((W - cw) // 2, 170))
    rays = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(rays)
    cx, cy = W // 2, 170 + ch // 2
    import math
    for i in range(24):  # 从卡中心向外放射的光
        a = i * math.pi * 2 / 24
        dr.polygon([(cx, cy), (cx + 1400 * math.cos(a - 0.03), cy + 1400 * math.sin(a - 0.03)),
                    (cx + 1400 * math.cos(a + 0.03), cy + 1400 * math.sin(a + 0.03))], fill=(255, 225, 170, 60))
    rays = rays.filter(ImageFilter.GaussianBlur(6))
    k3.alpha_composite(rays)
    panel_title(k3, 'K3 0.4–0.9s 画面冲出卡框', '框留原位并淡出，卡内画面放大到全屏')
    # K4/K5：全屏视频（用回忆 CG 代替视频画面）
    k4 = panel_title(cover(m1, W, H).convert('RGBA'), 'K4 0.9s– 全屏视频播放（6–8s）', '示意画面=回忆1 CG；成片由美术按首帧出')
    k5 = panel_title(cover(m2, W, H).convert('RGBA'), 'K5 视频中段：贴近镜头的互动', '示意画面=回忆2 CG；只有 1 条视频')
    # K6：缩回卡里
    k6 = detail_page(t3, '等级 7 · 已收录', (170, 30, 40), '可在详情页重看', extra_glow=(255, 70, 50), card_scale=0.92, btn='重看影像')
    panel_title(k6, 'K6 末 0.5s 画面缩回卡框', '回到详情页，按钮变「重看影像」')
    strip([k1, k2, k3, k4, k5, k6], os.path.join(OUT, '02_飞出视频关键帧.png'), scale=0.42)

    # 03 等级链
    items = [('LV1', '获取卡面', f1), ('LV2', '回忆 I', m1), ('LV3', '第二卡面', f2), ('LV4', '回忆 II', m2),
             ('LV5', '动态卡面 I', f1), ('LV6', '动态卡面 II', f2), ('LV7', '珍藏影像（飞出）', t3)]
    cw, chh = 300, 450
    out = Image.new('RGB', (len(items) * (cw + 30) + 30, chh + 220), (24, 18, 12))
    d = ImageDraw.Draw(out)
    for i, (lv, name, im) in enumerate(items):
        x = 30 + i * (cw + 30)
        c = cover(im, cw, chh)
        if i == 6:
            g = Image.new('RGB', (cw + 16, chh + 16), (230, 60, 40)); out.paste(g, (x - 8, 52))
        out.paste(c, (x, 60))
        col = (255, 120, 90) if i == 6 else (255, 220, 150)
        d.text((x + 10, chh + 80), lv, font=font(44), fill=col)
        d.text((x + 10, chh + 140), name, font=font(32, False), fill=(235, 225, 205))
    d.text((30, 6), '等级链：现役 LV1–LV6 不变，新增 LV7「珍藏影像」（只对新卡开）', font=font(34), fill=(255, 230, 170))
    p = os.path.join(OUT, '03_等级链LV1-LV7.png'); out.save(p); print('saved', p, out.size)


if __name__ == '__main__':
    main()
