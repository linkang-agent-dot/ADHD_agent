# -*- coding: utf-8 -*-
"""远航船长 头像框 + 铭牌 换色：绿 → 深海蓝（10-22 用户「头像框和铭牌一起改」，远航赛主色深蓝+金）。
只动绿色色相（H 75°~175°）的像素，金/白/木/皮不动；形状不变 ⇒ NameplateDeco 登记的外扩/内边距仍然有效。
用法：python recolor_blue.py  → 蓝版/ 下同名输出 + 对比_绿改蓝.png
"""
import os
import numpy as np
from PIL import Image

TARGET_H = 214 / 360.0   # 深海蓝
SAT_MUL = 0.95
VAL_MUL = 0.92
UI = r'C:/x3-project/client/Assets/Res/UI/'
SRC = {
    'NP_125_self.png': UI + 'Chat/Sprite/Nameplate/NP_125_self.png',
    'NP_125_other.png': UI + 'Chat/Sprite/Nameplate/NP_125_other.png',
    'NP_125_map.png': UI + 'Chat/Sprite/Nameplate/NP_125_map.png',
    'img_Activity_regatta_title_captain.png': UI + 'Spirits/ActivityImg_Download/img_Activity_regatta_title_captain.png',
    'icon_global_regattatitle_captain.png': UI + 'Spirits/ItemIcons/New/icon_global_regattatitle_captain.png',
    '候选A_frame.png': '候选/captain_frame_raw_256.png',
    '候选B_frame.png': '候选/captain_frame_raw_alt1_256.png',
}


def rgb_to_hsv(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx, mn = a.max(-1), a.min(-1)
    d = mx - mn
    h = np.zeros_like(mx)
    m = d > 1e-6
    rr = m & (mx == r)
    gg = m & (mx == g) & ~rr
    bb = m & ~rr & ~gg
    h[rr] = ((g - b)[rr] / d[rr]) % 6
    h[gg] = (b - r)[gg] / d[gg] + 2
    h[bb] = (r - g)[bb] / d[bb] + 4
    h = h / 6.0
    s = np.where(mx > 1e-6, d / np.maximum(mx, 1e-6), 0)
    return h, s, mx


def hsv_to_rgb(h, s, v):
    i = np.floor(h * 6).astype(int) % 6
    f = h * 6 - np.floor(h * 6)
    p, q, t = v * (1 - s), v * (1 - f * s), v * (1 - (1 - f) * s)
    out = np.zeros(h.shape + (3,))
    for k, (x, y, z) in enumerate([(v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q)]):
        mk = i == k
        out[mk] = np.stack([x[mk], y[mk], z[mk]], -1)
    return out


def recolor(im):
    a = np.asarray(im.convert('RGBA')).astype(np.float64) / 255.0
    h, s, v = rgb_to_hsv(a[..., :3])
    deg = h * 360
    green = (deg > 75) & (deg < 175) & (s > 0.18)
    # 边缘渐变：色相离绿区边界越近权重越低，避免硬边
    w = np.clip(np.minimum(deg - 75, 175 - deg) / 15.0, 0, 1) * np.clip((s - 0.18) / 0.12, 0, 1)
    nh = np.where(green, TARGET_H, h)
    ns = np.where(green, np.clip(s * SAT_MUL, 0, 1), s)
    nv = np.where(green, v * VAL_MUL, v)
    rgb2 = hsv_to_rgb(nh, ns, nv)
    rgb = a[..., :3] * (1 - w[..., None]) + rgb2 * w[..., None]
    out = np.dstack([rgb, a[..., 3:]])
    return Image.fromarray((out * 255).round().clip(0, 255).astype(np.uint8), 'RGBA')


os.makedirs('蓝版', exist_ok=True)
pairs = []
for name, src in SRC.items():
    im = Image.open(src).convert('RGBA')
    new = recolor(im)
    new.save(os.path.join('蓝版', name))
    pairs.append((im, new))
    print(name, im.size)

# 对比图：每行 旧 | 新
H = 0
rows = []
for o, n in pairs:
    s = min(1.0, 420 / o.width)
    rows.append((o.resize((int(o.width * s), int(o.height * s))), n.resize((int(o.width * s), int(o.height * s)))))
    H += int(o.height * s) + 16
c = Image.new('RGBA', (900, H + 16), (40, 44, 60, 255))
y = 16
for o, n in rows:
    c.alpha_composite(o, (16, y))
    c.alpha_composite(n, (460, y))
    y += o.height + 16
c.convert('RGB').save('对比_绿改蓝.png')
print('sheet ok')
