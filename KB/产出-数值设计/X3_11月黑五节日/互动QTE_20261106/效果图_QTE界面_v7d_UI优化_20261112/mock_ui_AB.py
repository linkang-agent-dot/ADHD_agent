# -*- coding: utf-8 -*-
# 艾琳娜 v7d QTE UI 两版效果图（静帧示意；呼吸/爆点动效在素材清单里写参数）
import math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
O = os.path.dirname(os.path.abspath(__file__)) + os.sep  # 底图在 底图\ 子目录：跑之前把 clean_*/cur_* 拷到同级或改这里
W, H, S = 720, 1280, 2                 # 2x 超采样
EMO = r'C:\Windows\Fonts\seguiemj.ttf'
YAH = r'C:\Windows\Fonts\msyh.ttc'
KAI = r'C:\Windows\Fonts\simkai.ttf'
QTE = [  # 来自 FINAL 游戏包 json（pos 归一化）
    dict(kind='tap',   pos=(0.118, 0.578), label='牵起她的手', icon='\u270B'),
    dict(kind='swipe', pos=(0.417, 0.469), label='褪下长裙',   icon='\u270B', dist=0.234),
    dict(kind='tap',   pos=(0.139, 0.648), label='抱住她',     icon='\U0001F496', hug=True),
    dict(kind='tap',   pos=(0.500, 0.258), label='吻她',       icon='\U0001F48B', kiss=True),
]
ROSE = (255, 150, 180); GOLD = (232, 200, 140); WHITE = (255, 255, 255)

def heart_pts(cx, cy, r, n=120):
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x * r / 16, cy - y * r / 16))
    return pts

def glow(layer, rad, strength=1.6):
    g = layer.filter(ImageFilter.GaussianBlur(rad))
    a = g.split()[3].point(lambda v: min(255, int(v * strength)))
    g.putalpha(a); return g

def glyph(ch, size, color, emoji=True):
    f = ImageFont.truetype(EMO if emoji else YAH, size)
    im = Image.new('RGBA', (size * 2, size * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((size // 2, size // 3), ch, font=f, fill=color + (255,))
    bb = im.getbbox(); return im.crop(bb)

def paste_c(base, im, cx, cy):
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def place_label(q, cx, cy, R, w_est):
    x = q['pos'][0] * W * S
    if q.get('kiss'):
        return cx + R * 1.6 + w_est / 2, cy - 14 * S          # 吻：放在圈右侧，避开嘴唇
    if q['kind'] == 'swipe':
        return cx + R * 1.5 + w_est / 2, cy - 14 * S          # 滑：放在起点右侧，避开轨迹
    lx = min(max(x, w_est / 2 + 18 * S), W * S - w_est / 2 - 18 * S)
    return lx, cy + R * 1.8

def text_c(d, cx, y, s, font, fill, shadow=True):
    w = d.textlength(s, font=font)
    if shadow:
        for dx, dy in ((0, 2), (0, 3)):
            d.text((cx - w / 2 + dx, y + dy), s, font=font, fill=(0, 0, 0, 110))
    d.text((cx - w / 2, y), s, font=font, fill=fill)
    return w

# ---------------- A：细光·深空风 ----------------
def draw_A(q):
    L = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    cx, cy = q['pos'][0] * W * S, q['pos'][1] * H * S; R = 34 * S
    core = Image.new('RGBA', L.size, (0, 0, 0, 0)); dc = ImageDraw.Draw(core)
    if q.get('hug'):
        dc.line(heart_pts(cx, cy, R * 1.25) + [heart_pts(cx, cy, R * 1.25)[0]], fill=WHITE + (235,), width=2 * S)
        dc.polygon(heart_pts(cx, cy, R * 0.45), fill=ROSE + (230,))
    else:
        dc.ellipse([cx - R, cy - R, cx + R, cy + R], outline=WHITE + (235,), width=2 * S)
        dc.ellipse([cx - R * 1.45, cy - R * 1.45, cx + R * 1.45, cy + R * 1.45], outline=WHITE + (70,), width=1 * S)
        if q.get('kiss'):
            g = glyph('\U0001F48B', 34 * S, ROSE); paste_c(core, g, cx, cy)
        else:
            dc.polygon(heart_pts(cx, cy + 2 * S, R * 0.42), fill=ROSE + (235,))
    L.alpha_composite(glow(core, 9 * S, 1.3)); L.alpha_composite(core)
    # 环绕小爱心粒子
    rnd = random.Random(len(q['label']))
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.4; rr = R * (1.75 + rnd.random() * 0.35)
        hx, hy = cx + rr * math.cos(a), cy + rr * math.sin(a); hs = (4 + rnd.random() * 4) * S
        p = Image.new('RGBA', L.size, (0, 0, 0, 0)); ImageDraw.Draw(p).polygon(heart_pts(hx, hy, hs), fill=WHITE + (int(120 + 100 * rnd.random()),))
        L.alpha_composite(glow(p, 3 * S, 1.2)); L.alpha_composite(p)
    # 动作图标（手势）
    if not q.get('kiss') and not q.get('hug'):
        g = glyph(q['icon'], 40 * S, WHITE); gl = Image.new('RGBA', L.size, (0, 0, 0, 0))
        ox = cx + R * 1.1 if q['pos'][0] < 0.7 else cx - R * 1.1
        paste_c(gl, g, ox, cy - R * 1.2); L.alpha_composite(glow(gl, 6 * S, 1.0)); L.alpha_composite(gl)
    # 滑动：心形轨迹 + 箭头
    if q['kind'] == 'swipe':
        dist = q['dist'] * H * S; tr = Image.new('RGBA', L.size, (0, 0, 0, 0)); dt = ImageDraw.Draw(tr)
        for k in range(1, 7):
            y = cy + R + dist * k / 7; al = int(230 * (1 - k / 8))
            dt.polygon(heart_pts(cx, y, (10 - k * 0.6) * S), fill=ROSE + (min(255, al + 25),))
        ay = cy + R + dist
        for off in (0, 14 * S):
            dt.line([(cx - 14 * S, ay - 14 * S + off), (cx, ay + off), (cx + 14 * S, ay - 14 * S + off)], fill=WHITE + (240 - off // S * 8,), width=3 * S)
        gh = glyph('✋', 34 * S, WHITE); gh.putalpha(gh.split()[3].point(lambda v: v * 6 // 10)); paste_c(tr, gh, cx + 26 * S, cy + R + dist * 0.55)
        L.alpha_composite(glow(tr, 4 * S, 1.2)); L.alpha_composite(tr)
    # 标签：小白字、无底框
    f = ImageFont.truetype(YAH, 25 * S); we = d.textlength(q['label'], font=f)
    lx, ty = place_label(q, cx, cy, R, we)
    text_c(d, lx, ty, q['label'], f, WHITE + (245,))
    return L.resize((W, H), Image.LANCZOS)

# ---------------- B：浪漫·爱心 ----------------
def draw_B(q):
    L = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    cx, cy = q['pos'][0] * W * S, q['pos'][1] * H * S; R = 34 * S
    core = Image.new('RGBA', L.size, (0, 0, 0, 0)); dc = ImageDraw.Draw(core)
    hp = heart_pts(cx, cy, R * 1.25)
    dc.polygon(hp, fill=ROSE + (70,))
    dc.line(hp + [hp[0]], fill=(255, 210, 225, 255), width=3 * S)
    hp2 = heart_pts(cx, cy - 2 * S, R * 1.55); dc.line(hp2 + [hp2[0]], fill=GOLD + (150,), width=1 * S)
    if q.get('kiss'):
        paste_c(core, glyph('\U0001F48B', 40 * S, (255, 90, 140)), cx, cy - 2 * S)
    elif q.get('hug'):
        paste_c(core, glyph('\U0001F91D', 34 * S, WHITE), cx, cy - 4 * S)
    elif q['kind'] == 'swipe':
        paste_c(core, glyph('\u270B', 32 * S, WHITE), cx, cy - 4 * S)
    else:
        paste_c(core, glyph('\u270B', 32 * S, WHITE), cx, cy - 4 * S)
    L.alpha_composite(glow(core, 12 * S, 1.6)); L.alpha_composite(core)
    # 花瓣/爱心粒子（更多更大，向外飘）
    rnd = random.Random(7 + len(q['label']))
    for k in range(12):
        a = rnd.random() * 2 * math.pi; rr = R * (1.9 + rnd.random() * 1.3)
        hx, hy = cx + rr * math.cos(a), cy + rr * math.sin(a) - 10 * S; hs = (4 + rnd.random() * 7) * S
        col = ROSE if k % 3 else GOLD
        p = Image.new('RGBA', L.size, (0, 0, 0, 0)); ImageDraw.Draw(p).polygon(heart_pts(hx, hy, hs), fill=col + (int(110 + 120 * rnd.random()),))
        L.alpha_composite(glow(p, 4 * S, 1.3)); L.alpha_composite(p)
    if q['kind'] == 'swipe':
        dist = q['dist'] * H * S; tr = Image.new('RGBA', L.size, (0, 0, 0, 0)); dt = ImageDraw.Draw(tr)
        y0 = cy + R * 1.5
        for k in range(28):
            y = y0 + (dist - R) * k / 28; dt.ellipse([cx - 3 * S, y - 3 * S, cx + 3 * S, y + 3 * S], fill=(255, 200, 220, int(220 * (1 - k / 32))))
        ay = y0 + dist - R
        dt.polygon(heart_pts(cx, ay + 6 * S, 11 * S), fill=ROSE + (240,))
        L.alpha_composite(glow(tr, 5 * S, 1.3)); L.alpha_composite(tr)
    # 标签：楷体 + 两侧小爱心 + 渐隐金线
    f = ImageFont.truetype(KAI, 31 * S); lab = q['label']
    lx, ty = place_label(q, cx, cy, R * 1.15, d.textlength(lab, font=f) + 44 * S)
    w = text_c(d, lx, ty, lab, f, (255, 236, 242, 255))
    hf = ImageFont.truetype(EMO, 16 * S)
    for sx in (-1, 1):
        g = glyph('\u2764', 14 * S, ROSE); paste_c(L, g, lx + sx * (w / 2 + 16 * S), ty + 17 * S)
    ln = Image.new('RGBA', L.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(ln)
    for i in range(int(w + 60 * S)):
        x = lx - (w + 60 * S) / 2 + i; al = int(200 * math.sin(math.pi * i / (w + 60 * S)))
        dl.point((x, ty + 46 * S), fill=GOLD + (al,)); dl.point((x, ty + 47 * S), fill=GOLD + (al,))
    L.alpha_composite(ln)
    return L.resize((W, H), Image.LANCZOS)

# ---------------- 字幕 ----------------
def sub(name, text, style):
    L = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    y = int(H * S * 0.80)
    fn = ImageFont.truetype(YAH, 19 * S); ft = ImageFont.truetype(YAH, 27 * S)
    if style == 'A':
        nw = d.textlength(name, font=fn); cx = W * S / 2
        d.text((cx - 110 * S, y), name, font=fn, fill=GOLD + (255,))
        d.line([(cx - 110 * S, y + 30 * S), (cx - 110 * S + 150 * S, y + 30 * S)], fill=GOLD + (200,), width=1 * S)
        text_c(d, cx, y + 42 * S, text, ft, WHITE + (250,))
    else:
        cx = W * S / 2
        g = glyph('\u2764', 12 * S, ROSE); paste_c(L, g, cx - 118 * S, y + 14 * S)
        d.text((cx - 104 * S, y), name, font=fn, fill=(255, 205, 220, 255))
        ln = Image.new('RGBA', L.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(ln)
        for i in range(240 * S):
            al = int(210 * (1 - i / (240 * S))); dl.point((cx - 120 * S + i, y + 31 * S), fill=GOLD + (al,))
        L.alpha_composite(ln)
        text_c(d, cx, y + 42 * S, text, ImageFont.truetype(KAI, 30 * S), (255, 244, 248, 255))
    return L.resize((W, H), Image.LANCZOS)

def label(im, s, sz=26):
    d = ImageDraw.Draw(im); f = ImageFont.truetype(YAH, sz)
    d.rectangle([0, 0, d.textlength(s, font=f) + 16, sz + 14], fill=(0, 0, 0, 200)); d.text((8, 4), s, font=f, fill=(255, 230, 120))
    return im

rows = []
for i, q in enumerate(QTE, 1):
    base = Image.open(O + f'clean_q{i}.png').convert('RGBA')
    cur = Image.open(O + f'cur_q{i}.png').convert('RGBA')
    a = base.copy(); a.alpha_composite(draw_A(q)); b = base.copy(); b.alpha_composite(draw_B(q))
    a.convert('RGB').save(O + f'A_q{i}.png'); b.convert('RGB').save(O + f'B_q{i}.png')
    rows.append([label(cur, f'现状 QTE{i}'), label(a, f'A 细光·深空风 QTE{i}'), label(b, f'B 浪漫·爱心 QTE{i}')])
base = Image.open(O + 'clean_sub.png').convert('RGBA'); cur = Image.open(O + 'cur_sub.png').convert('RGBA')
a = base.copy(); a.alpha_composite(sub('艾琳娜', '……别走了。', 'A')); b = base.copy(); b.alpha_composite(sub('艾琳娜', '……别走了。', 'B'))
a.convert('RGB').save(O + 'A_sub.png'); b.convert('RGB').save(O + 'B_sub.png')
rows.append([label(cur, '现状 字幕'), label(a, 'A 字幕（p11 样式）'), label(b, 'B 字幕')])
sc = 0.5; cw, ch = int(W * sc), int(H * sc)
sheet = Image.new('RGB', (cw * 3 * 5 + 40, ch + 0), (20, 20, 26))
# 拼成 3 行(现状/A/B) × 5 列(QTE1-4+字幕)
sheet = Image.new('RGB', (cw * 5, ch * 3), (20, 20, 26))
for c, r in enumerate(rows):
    for rr, im in enumerate(r):
        sheet.paste(im.convert('RGB').resize((cw, ch), Image.LANCZOS), (c * cw, rr * ch))
sheet.save(O + 'compare_sheet.png'); print('ok')

# ---------------- 动效分帧：待点(呼吸小/大) → 点中爆点 ----------------
def burst(q, style, phase):
    L = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0))
    cx, cy = q['pos'][0] * W * S, q['pos'][1] * H * S
    rnd = random.Random(3); R = 34 * S
    n = 16 if style == 'A' else 26
    for k in range(n):
        a = 2 * math.pi * k / n + rnd.random() * 0.3; rr = R * (1.6 + phase * 2.2) * (0.8 + rnd.random() * 0.5)
        hx, hy = cx + rr * math.cos(a), cy + rr * math.sin(a) - phase * 20 * S
        hs = ((5 if style == 'A' else 8) + rnd.random() * 6) * S * (1.2 - 0.5 * phase)
        col = (WHITE if style == 'A' and k % 2 else ROSE) if style == 'A' else (ROSE if k % 3 else GOLD)
        p = Image.new('RGBA', L.size, (0, 0, 0, 0)); ImageDraw.Draw(p).polygon(heart_pts(hx, hy, hs), fill=col + (int(240 * (1 - phase * 0.6)),))
        L.alpha_composite(glow(p, 4 * S, 1.3)); L.alpha_composite(p)
    ring = Image.new('RGBA', L.size, (0, 0, 0, 0)); dr = ImageDraw.Draw(ring); rr = R * (1.2 + phase * 1.4)
    if style == 'A': dr.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=WHITE + (int(220 * (1 - phase)),), width=3 * S)
    else:
        hp = heart_pts(cx, cy, rr * 1.2); dr.line(hp + [hp[0]], fill=(255, 210, 225, int(230 * (1 - phase))), width=4 * S)
    L.alpha_composite(glow(ring, 8 * S, 1.4)); L.alpha_composite(ring)
    return L.resize((W, H), Image.LANCZOS)

q = QTE[3]; base = Image.open(O + 'clean_q4.png').convert('RGBA'); box = (180, 150, 580, 550)
strips = []
for st, fn in (('A', draw_A), ('B', draw_B)):
    fr = []
    for sc_, tag in ((0.92, '待点·呼吸(小)'), (1.08, '待点·呼吸(大)')):
        ui = fn(q); w2, h2 = int(W * sc_), int(H * sc_)
        cx, cy = q['pos'][0] * W, q['pos'][1] * H
        big = ui.resize((w2, h2), Image.LANCZOS); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        lay.alpha_composite(big, (int(cx - cx * sc_), int(cy - cy * sc_)))
        im = base.copy(); im.alpha_composite(lay); fr.append(label(im.crop(box), f'{st} {tag}', 20))
    for ph, tag in ((0.25, '点中 0.1s'), (0.7, '点中 0.3s')):
        im = base.copy(); im.alpha_composite(burst(q, st, ph)); fr.append(label(im.crop(box), f'{st} {tag}', 20))
    row = Image.new('RGB', (400 * 4, 400)); [row.paste(f.convert('RGB'), (i * 400, 0)) for i, f in enumerate(fr)]; strips.append(row)
mo = Image.new('RGB', (1600, 800)); mo.paste(strips[0], (0, 0)); mo.paste(strips[1], (0, 400)); mo.save(O + 'motion_q4.png'); print('motion ok')

