# -*- coding: utf-8 -*-
"""异族大富翁 · 格子踩满升级表现 离线拼图示意（PIL，不碰 Unity，不生图）。
底图 = 定稿 01b_主地图_16格菱形版.png；所有叠加物（等级描边/侧面染色/等级牌/进度点/特效）均为示意，
不是生产资源。数值按 12-01 数值草案 nb_design.py：hits=[3,3]（每级踩 3 次）、maxlv=3、LevelByType=True。
用法：python make_mockups.py  → 输出到 ../mock/
"""
import math, os
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BASE = os.path.join(os.path.dirname(ROOT), 'frames', '01b_主地图_16格菱形版.png')
OUT = os.path.join(ROOT, 'mock'); os.makedirs(OUT, exist_ok=True)
FB = 'C:/Windows/Fonts/msyhbd.ttc'; FR = 'C:/Windows/Fonts/msyh.ttc'
def F(sz, bold=True): return ImageFont.truetype(FB if bold else FR, sz)

# 底图上可见的 18 块雪台（含起点星台、棋子所在台、篝火台）；中心=台面中心，hw/hh=台面菱形半宽/半高
CELLS = {
    'ice_top': (545, 492), 'cannon_tr': (676, 574), 'fireplace': (818, 650), 'ice_r': (938, 712),
    'swords': (946, 846), 'anvil': (946, 985), 'xbow_r': (946, 1108), 'ginger': (846, 1196),
    'market_r': (692, 1262), 'start': (542, 1345), 'tree': (396, 1262), 'market_l': (246, 1176),
    'xbow_l': (142, 1098), 'gear_lo': (138, 972), 'cannon_l': (136, 846), 'gear_up': (146, 716),
    'archer': (292, 632), 'campfire': (420, 560),
}
HW, HH = 96, 50
LV = {  # 等级配色：1 霜白(无描边) / 2 冰蓝 / 3 紫晶 / MAX 金
    1: dict(name='Lv.1', rim=None, side=None, pill=(120, 136, 160)),
    2: dict(name='Lv.2', rim=(80, 200, 255), side=(60, 160, 255), pill=(28, 120, 220)),
    3: dict(name='Lv.3', rim=(196, 120, 255), side=(150, 80, 235), pill=(120, 60, 200)),
    'MAX': dict(name='MAX', rim=(255, 206, 70), side=(255, 170, 40), pill=(214, 140, 20)),
}

# 台面四角相对中心的偏移（按 01b 火炮/壁炉台实测：斜菱形，前沿 L→B 长、B→R 短）
CORNERS = [(-21, -37), (94, -3), (21, 40), (-95, 2)]  # T, R, B, L
DEPTH = 28
def rhombus(c, s=1.0, dy=0):
    x, y = c; return [(x + ox * s, y + oy * s + dy) for ox, oy in CORNERS]

def glow_layer(size, draw_fn, blur=10, strength=2):
    lay = Image.new('RGBA', size, (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(lay))
    g = lay.filter(ImageFilter.GaussianBlur(blur)); out = Image.new('RGBA', size, (0, 0, 0, 0))
    for _ in range(strength): out = Image.alpha_composite(out, g)
    return Image.alpha_composite(out, lay)

def draw_level(im, c, lv, prog=0, need=3, show_pips=True, highlight=1.0):
    """在 im(RGBA) 上给格子 c 叠加等级表现：台面描边+侧面染色+等级牌+进度点"""
    st = LV[lv]; x, y = c
    if st['side']:
        side = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(side)
        a = int(110 * highlight)
        T, R, B, L = rhombus(c)
        d.polygon([L, B, (B[0], B[1] + DEPTH), (L[0], L[1] + DEPTH)], fill=st['side'] + (a,))
        d.polygon([B, R, (R[0], R[1] + DEPTH), (B[0], B[1] + DEPTH)], fill=tuple(int(v * .8) for v in st['side']) + (a,))
        im.alpha_composite(side)
    if st['rim']:
        w = 7 if lv == 'MAX' else 5
        im.alpha_composite(glow_layer(im.size, lambda d: d.line(rhombus(c) + [rhombus(c)[0]], fill=st['rim'] + (int(255 * highlight),), width=w, joint='curve'), blur=9, strength=2))
    # 等级牌：台面前角下方
    d = ImageDraw.Draw(im); T, R, B, L = rhombus(c); px, py = L[0] - 8, L[1] + 8
    txt = st['name']; f = F(22)
    tw = d.textlength(txt, font=f); bw = tw + 18
    d.rounded_rectangle([px, py, px + bw, py + 30], 9, fill=st['pill'] + (240,), outline=(255, 255, 255, 230), width=2)
    if lv == 'MAX':
        crown = [(px + 4, py - 2), (px + 10, py - 16), (px + 16, py - 6), (px + 22, py - 18), (px + 28, py - 6), (px + 34, py - 16), (px + 40, py - 2)]
        d.polygon(crown, fill=(255, 214, 80, 255), outline=(150, 90, 0, 255))
    d.text((px + 9, py + 1), txt, font=f, fill=(255, 255, 255, 255), stroke_width=2, stroke_fill=(20, 30, 60, 255))
    # 进度点：台面正前方 need 个小菱形
    if show_pips and lv != 'MAX':
        for i in range(need):
            f_ = (i + 1.6) / (need + 1.6); cx = L[0] + (B[0] - L[0]) * f_ + 6; cy = L[1] + (B[1] - L[1]) * f_ + DEPTH + 14
            on = i < prog
            pts = [(cx, cy - 9), (cx + 9, cy), (cx, cy + 9), (cx - 9, cy)]
            d.polygon(pts, fill=((255, 230, 120, 255) if on else (30, 40, 70, 200)), outline=(255, 255, 255, 230))
    return im

def ring_burst(im, c, r, color, alpha=230, width=8):
    x, y = c
    im.alpha_composite(glow_layer(im.size, lambda d: d.ellipse([x - r, y - r * .52, x + r, y + r * .52], outline=color + (alpha,), width=width), blur=8, strength=2))

def light_pillar(im, c, color, h=260, w=70, alpha=150):
    x, y = c; lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(h):
        a = int(alpha * (1 - i / h)); ww = w * (1 - 0.4 * i / h)
        d.line([(x - ww / 2, y - i), (x + ww / 2, y - i)], fill=color + (a,))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6)))

def sparkles(im, c, color, n=14, rad=120, seed=1):
    import random; rnd = random.Random(seed); d = ImageDraw.Draw(im); x, y = c
    for _ in range(n):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(30, rad); sx, sy = x + r * math.cos(a), y - abs(r * math.sin(a)) * 1.2 - 20
        s = rnd.uniform(4, 9)
        d.polygon([(sx, sy - s * 2), (sx + s * .5, sy - s * .5), (sx + s * 2, sy), (sx + s * .5, sy + s * .5), (sx, sy + s * 2), (sx - s * .5, sy + s * .5), (sx - s * 2, sy), (sx - s * .5, sy - s * .5)], fill=color + (240,))

def float_text(im, pos, txt, size=46, fill=(255, 230, 90), stroke=(90, 40, 0)):
    d = ImageDraw.Draw(im); f = F(size); tw = d.textlength(txt, font=f)
    d.text((pos[0] - tw / 2, pos[1]), txt, font=f, fill=fill + (255,), stroke_width=4, stroke_fill=stroke + (255,))

def caption(im, txt, sub=None, y=0):
    d = ImageDraw.Draw(im); W = im.size[0]
    d.rectangle([0, y, W, y + (92 if sub else 60)], fill=(8, 14, 34, 225))
    d.text((24, y + 10), txt, font=F(34), fill=(255, 255, 255, 255))
    if sub: d.text((24, y + 54), sub, font=F(24, False), fill=(190, 210, 240, 255))

def base():
    return Image.open(BASE).convert('RGBA')

def crop_cell(im, c, w=300, h=300, up=170):
    x, y = c; return im.crop((x - w // 2, y - up, x + w // 2, y - up + h))

# ---------- ① 四态对比 ----------
def fig_states():
    c = CELLS['cannon_tr']; tiles = []
    for lv, prog in [(1, 1), (2, 2), (3, 0), ('MAX', 0)]:
        im = base(); draw_level(im, c, lv, prog)
        if lv == 'MAX':
            sparkles(im, c, (255, 225, 120), n=10, rad=110, seed=3)
        t = crop_cell(im, c, 320, 330, 190).resize((480, 495), Image.LANCZOS); tiles.append((lv, prog, t))
    W = 480 * 4 + 50; out = Image.new('RGBA', (W, 495 + 190), (10, 16, 36, 255))
    caption(out, '① 格子等级四态（同一火炮格）', '台面描边色 + 侧面染色 + 左前角等级牌；台前菱形点=本级进度（每级踩 3 次）')
    labels = {1: 'Lv.1 霜白·无描边（进度 1/3）', 2: 'Lv.2 冰蓝描边（进度 2/3）', 3: 'Lv.3 紫晶描边（进度 0/3）', 'MAX': '满级 金描边+皇冠牌·不再显示进度'}
    for i, (lv, prog, t) in enumerate(tiles):
        x = 10 + i * 490; out.alpha_composite(t, (x, 100))
        ImageDraw.Draw(out).text((x + 8, 100 + 500), labels[lv], font=F(24), fill=(255, 236, 170, 255))
    ImageDraw.Draw(out).text((20, 645), '注：12-01 数值草案上限=3 级时，Lv.3 直接使用「满级」金色态（紫晶态不用）；上限≥4 时按 白→蓝→紫→…→金 顺延。', font=F(20, False), fill=(170, 190, 220, 255))
    out.convert('RGB').save(os.path.join(OUT, 'M1_格子等级四态对比.png'))

# ---------- ② 全盘进度显示 ----------
STATE = {  # 草案 LevelByType：同类格共享等级（火=Lv2、冰=Lv1、武器=Lv3/满、回血=Lv1）
    'ice_top': (1, 2), 'ice_r': (1, 2), 'cannon_tr': (2, 1), 'fireplace': (2, 1), 'cannon_l': (2, 1), 'campfire': (2, 1),
    'swords': ('MAX', 0), 'anvil': ('MAX', 0), 'xbow_r': ('MAX', 0), 'xbow_l': ('MAX', 0), 'gear_lo': ('MAX', 0), 'gear_up': ('MAX', 0),
    'ginger': (1, 0), 'market_r': (1, 0),
}
def fig_board():
    im = base()
    for k, (lv, p) in STATE.items(): draw_level(im, CELLS[k], lv, p)
    # 棋子所在格（篝火）落格提示：进度点闪
    d = ImageDraw.Draw(im)
    # 图例
    lg = Image.new('RGBA', (1080, 150), (8, 14, 34, 215)); dl = ImageDraw.Draw(lg)
    dl.text((20, 10), '② 全盘一眼读等级：火=Lv.2（1/3）· 冰=Lv.1（2/3）· 武器=满级 · 回血=Lv.1', font=F(28), fill=(255, 255, 255, 255))
    dl.text((20, 56), '同类格共享等级（草案 LevelByType）→ 同色描边成组出现；进度点只显示本级进度，满级隐藏。', font=F(22, False), fill=(190, 210, 240, 255))
    dl.text((20, 92), '点任意格 → 详情浮窗：当前效果 / 下一级效果 / 还需踩 N 次（沿用 LastWar「格子等级+经验+下级预览」）', font=F(22, False), fill=(190, 210, 240, 255))
    im.alpha_composite(lg, (0, 1440))
    # 详情浮窗示意（指向火炮格）
    x, y = CELLS['cannon_tr']; bx, by = 640, 300
    d.rounded_rectangle([bx, by, bx + 400, by + 168], 16, fill=(16, 26, 58, 240), outline=(80, 200, 255, 255), width=3)
    d.text((bx + 16, by + 10), '寒铁火炮  Lv.2', font=F(28), fill=(140, 220, 255, 255))
    d.text((bx + 16, by + 52), '当前：火焰伤害 12', font=F(22, False), fill=(255, 255, 255, 255))
    d.text((bx + 16, by + 84), '下一级：火焰伤害 18', font=F(22, False), fill=(255, 220, 120, 255))
    d.text((bx + 16, by + 116), '再踩 2 次火系格升级（1/3）', font=F(22, False), fill=(200, 210, 230, 255))
    d.line([(bx + 60, by + 168), (x - 10, y - 40)], fill=(80, 200, 255, 255), width=3)
    im.crop((0, 260, 1080, 1600)).convert('RGB').save(os.path.join(OUT, 'M2_全盘等级与踩格进度.png'))

# ---------- ③ 升级瞬间关键帧 ----------
def fig_keyframes():
    c = CELLS['fireplace']; frames = []
    others = [CELLS[k] for k in ('cannon_tr', 'cannon_l', 'campfire')]
    # K1 落格：第 3 个进度点点亮 + 伤害飘字照常
    im = base()
    for k in ('cannon_tr', 'cannon_l', 'campfire'): draw_level(im, CELLS[k], 1, 3)
    draw_level(im, c, 1, 3)
    ring_burst(im, (c[0] - 5, c[1] + 62), 46, (255, 230, 120), 220, 5)
    float_text(im, (c[0] + 120, c[1] - 230), '-6', 54, (255, 140, 60), (80, 20, 0))
    float_text(im, (c[0] + 75, c[1] + 50), '3/3', 30, (255, 236, 150), (60, 30, 0))
    frames.append(('K1 · 0.00s 落格', '照常结算伤害；第 3 个进度点点亮', im))
    # K2 升级爆闪：本格光柱+冰蓝环，同类格同时脉冲（LevelByType）
    im = base()
    for o in others:
        draw_level(im, o, 2, 0, highlight=0.9); ring_burst(im, o, 110, (80, 200, 255), 200, 6)
    light_pillar(im, c, (120, 220, 255), 300, 120, 170)
    draw_level(im, c, 2, 0); ring_burst(im, c, 130, (120, 220, 255), 240, 9); ring_burst(im, c, 170, (200, 240, 255), 130, 4)
    sparkles(im, c, (220, 245, 255), 18, 150, 7)
    float_text(im, (c[0], c[1] - 270), '火系 Lv.2 ↑', 50, (150, 230, 255), (10, 40, 90))
    frames.append(('K2 · +0.05~0.45s 升级', '本格光柱+描边换色；同类 3 格同步脉冲环（不移镜头）', im))
    # K3 落定：新等级常驻，下一次火伤数字带等级角标
    im = base()
    for o in others: draw_level(im, o, 2, 0)
    draw_level(im, c, 2, 0)
    float_text(im, (c[0] + 120, c[1] - 230), '-12', 54, (255, 140, 60), (80, 20, 0))
    d = ImageDraw.Draw(im); d.rounded_rectangle([c[0] + 175, c[1] - 236, c[0] + 245, c[1] - 200], 10, fill=(28, 120, 220, 240)); d.text((c[0] + 183, c[1] - 234), 'Lv2', font=F(24), fill=(255, 255, 255, 255))
    frames.append(('K3 · 下一次踩火系格', '伤害数字跟等级牌同色角标，玩家把"变强"和"升级"连起来', im))
    tiles = [(a, b, im.crop((c[0] - 330, c[1] - 360, c[0] + 230, c[1] + 220)).resize((560, 580), Image.LANCZOS)) for a, b, im in frames]
    out = Image.new('RGBA', (560 * 3 + 40, 580 + 210), (10, 16, 36, 255))
    caption(out, '③ 升级瞬间关键帧（示意，单次升级总时长 ≤0.45s，不打断连续掷骰）', '跳过动画/连投加速时：K2 压缩为 0.15s 描边换色+飘字，不出光柱；同一次结算多次升级只播 1 次')
    for i, (a, b, t) in enumerate(tiles):
        x = 10 + i * 570; out.alpha_composite(t, (x, 100))
        dd = ImageDraw.Draw(out); dd.text((x + 6, 690), a, font=F(26), fill=(255, 236, 170, 255)); dd.text((x + 6, 730), b, font=F(20, False), fill=(200, 215, 240, 255))
    out.convert('RGB').save(os.path.join(OUT, 'M3_升级瞬间关键帧.png'))

# ---------- ④ 进度显示方案对比（点/环/数字） ----------
def fig_progress_options():
    c = CELLS['cannon_tr']; tiles = []
    # A 菱形点（推荐）
    im = base(); draw_level(im, c, 2, 2); tiles.append(('A 台前菱形点（推荐）', 'X≤5 时最清楚，和 WOS/LW 的分数同信息量', crop_cell(im, c, 320, 330, 190)))
    # B 数字分数
    im = base(); draw_level(im, c, 2, 0, show_pips=False); float_text(im, (c[0] + 40, c[1] + 44), '2/3', 30, (255, 255, 255), (20, 30, 60))
    tiles.append(('B 分数 2/3（WOS/LW 式）', '信息准但满盘数字噪；X>5 时用它', crop_cell(im, c, 320, 330, 190)))
    # C 台面环形
    im = base(); draw_level(im, c, 2, 0, show_pips=False)
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); x, y = c
    d.arc([x - 70, y - 36, x + 70, y + 36], 140, 140 + 240, fill=(255, 220, 110, 255), width=8)
    d.arc([x - 70, y - 36, x + 70, y + 36], 140 + 240, 140 + 360, fill=(40, 50, 80, 200), width=8)
    im.alpha_composite(lay); tiles.append(('C 台面环形', '被建筑模型遮挡，3D 斜俯视下读不清，不推荐', crop_cell(im, c, 320, 330, 190)))
    out = Image.new('RGBA', (480 * 3 + 40, 495 + 200), (10, 16, 36, 255))
    caption(out, '④ 踩格进度三种显示对比（同一格 Lv.2，进度 2/3）')
    for i, (a, b, t) in enumerate(tiles):
        x = 10 + i * 490; out.alpha_composite(t.resize((480, 495), Image.LANCZOS), (x, 70))
        dd = ImageDraw.Draw(out); dd.text((x + 6, 580), a, font=F(26), fill=(255, 236, 170, 255)); dd.text((x + 6, 622), b, font=F(20, False), fill=(200, 215, 240, 255))
    out.convert('RGB').save(os.path.join(OUT, 'M4_进度显示方案对比.png'))

if __name__ == '__main__':
    fig_states(); fig_board(); fig_keyframes(); fig_progress_options(); print('ok', os.listdir(OUT))
