# -*- coding: utf-8 -*-
"""X3 铭牌（PlayerTitle Category=2）通用出图+量参数：由「头衔气泡图标」生成聊天九宫格 self/other，由「去尖角版」生成大地图 map，
量出 spriteBorder / NameplateDeco 三张表数值，并出聊天/大地图套用模拟预览。
（2026-10-16 由 KB/产出-数值设计/X3_联盟总动员/数值/build_regatta_nameplates.py 泛化：远航赛 120~125 先例，万圣福箱榜 114~119 首用）

用法：python x3_nameplate_build.py <spec.json> <输出目录>
spec.json：
  {"msg": "预览气泡里的示例文字",
   "sets": [{"id": 114, "name": "月蚀·璀璨冠", "self_src": "<带右侧尖角、已透明的铭牌图>", "map_src": "<同图去尖角、已透明>",
             "tail_rule": "tip|body（可选，默认 tip；尖角离本体右沿 >15px 时用 body，否则原生气泡右侧露边）"}, ...]}
输出：NP_<id>_self/_other/_map.png、nameplate_metrics.json、_模拟_聊天_self.png/_模拟_聊天_other.png/_模拟_大地图_map.png
下一步落库：x3_nameplate_register.py

规格照现役 NP_104~208：
- 聊天版高 175（宽随图），大地图版高 114；中心是实底面板（现役件都是实底，铭牌整块盖住气泡）
- other = self 水平镜像（现役 other 与 self 同配色，只是尖角朝左）；meta spriteBorder 左右互换
- spriteBorder：取「alpha 剖面与众数剖面一致」的最长平直列段/行段作为可拉伸中段，其余为固定区（角饰/尖角整块留在固定区）
- sNodeExpand / sNodeOffset：ex = 图边缘到框体外接矩形的距离 + 4（NameplateDeco 注释里的量法）；
  框体右沿取「尖角尖 - 7px」——用现役 11 套反推校准（垂直量与现役差 ≤4px，水平量用 -7 后差 ≤2px）
- sMapBorder = map 版 spriteBorder（NameplateDeco 注释：map padding 就等于 border）
"""
import json
import os
import sys
from collections import Counter

import numpy as np
from PIL import Image, ImageDraw, ImageFont

MSG = '你好～'
SELF_H, MAP_H = 175, 114
TAIL_INSET = 7  # 现役件反推：气泡本体右沿 = 尖角尖往里 7px


def trim(im):
    a = im.getchannel('A').point(lambda v: 255 if v > 8 else 0)
    return im.crop(a.getbbox())


def fit_h(im, h):
    return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)


def longest_plain(mask, axis):
    prof = mask.T if axis == 0 else mask
    keys = [p.tobytes() for p in prof]
    # 只在「铭牌本体」的行/列里找众数：不透明像素数 ≥ 最满那行/列的一半。
    # 2026-10-22 黑五 127~132 实证：挂坠细链那几十行剖面完全相同，不过滤会被当成可拉伸段，
    # 量出 expand 183（正常 30 左右），框体整体错位。
    fill = prof.sum(axis=1)
    body = fill >= fill.max() * 0.5
    mode = Counter(k for k, ok in zip(keys, body) if ok).most_common(1)[0][0]
    # 本地改动（2026-12-14 圣诞 352~354/364）：允许与众数剖面差 ≤2 像素（底边抗锯齿单像素噪点会把可拉伸段切碎，352 实测 left 102→62）
    mode_arr = np.frombuffer(mode, dtype=prof.dtype)
    best, cur = (0, -1), None
    for i, k in enumerate(keys):
        if int((prof[i] != mode_arr).sum()) > 2:
            cur = None
            continue
        cur = (cur[0], i) if cur else (i, i)
        if cur[1] - cur[0] > best[1] - best[0]:
            best = cur
    return best


def measure(im, tail, tail_rule='tip'):
    a = np.array(im.getchannel('A')) > 128
    H, W = a.shape
    c0, c1 = longest_plain(a, 0)
    r0, r1 = longest_plain(a, 1)
    col, row = a[:, (c0 + c1) // 2], a[(r0 + r1) // 2, :]
    T, B = int(np.argmax(col)), int(H - 1 - np.argmax(col[::-1]))
    L, R = int(np.argmax(row)), int(W - 1 - np.argmax(row[::-1]))
    # tail_rule='body'：尖角大（离本体右沿 >15px）时，「尖角尖-7」会把框体右沿算出本体外，原生气泡从右侧露出来；
    # 改用本体右沿（可拉伸行段的最右不透明像素）。2026-11-05 海妖深渊·冠 133~135 实证。
    if tail and tail_rule == 'tip':
        up = a[T:(T + B) // 2, :]
        R = int(max(W - 1 - np.argmax(r[::-1]) for r in up if r.any())) - TAIL_INSET
    ex = dict(L=L + 4, R=W - 1 - R + 4, T=T + 4, B=H - 1 - B + 4)
    border = [c0, H - 1 - r1, W - 1 - c1, r0]  # x左 y下 z右 w上（Unity spriteBorder 同序）
    return dict(size=[W, H], border=border, stretch=[c0, c1, r0, r1],
                expand=[ex['L'] + ex['R'], ex['T'] + ex['B']],
                offset=[(ex['R'] - ex['L']) / 2, (ex['T'] - ex['B']) / 2])


def slice9(im, border, w, h):
    """按 spriteBorder 九宫格拉伸到 w×h（模拟 Unity Image.Sliced）。"""
    x, y, z, t = border
    W, H = im.size
    xs, ys = [0, x, W - z, W], [0, t, H - y, H]
    tx, ty = [0, x, w - z, w], [0, t, h - y, h]
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    for i in range(3):
        for j in range(3):
            src = im.crop((xs[i], ys[j], xs[i + 1], ys[j + 1]))
            dw, dh = tx[i + 1] - tx[i], ty[j + 1] - ty[j]
            if dw > 0 and dh > 0 and src.width > 0 and src.height > 0:
                out.alpha_composite(src.resize((dw, dh), Image.LANCZOS), (tx[i], ty[j]))
    return out


def font(sz):
    for f in (r'C:\Windows\Fonts\msyhbd.ttc', r'C:\Windows\Fonts\msyh.ttc', r'C:\Windows\Fonts\simhei.ttf'):
        if os.path.exists(f):
            return ImageFont.truetype(f, sz)
    return ImageFont.load_default()


def mock_chat(sets, metrics, side, out_path):
    """每套铭牌套在一条聊天气泡上：气泡本体 360×110（绿=自己 / 白=别人），节点 = 本体 + expand，再按 offset 挪。"""
    BW, BH, ROW = 360, 110, 230
    canvas = Image.new('RGBA', (900, 40 + ROW * len(sets)), (34, 40, 52, 255))
    d = ImageDraw.Draw(canvas)
    f_name, f_msg = font(22), font(26)
    for n, (k, tid, cn) in enumerate(sets):
        m = metrics[str(tid)]
        im = Image.open(os.path.join(OUT, f'NP_{tid}_{side}.png')).convert('RGBA')
        border = m['self_border'] if side == 'self' else [m['self_border'][2], m['self_border'][1], m['self_border'][0], m['self_border'][3]]
        ox, oy = m['offset'] if side == 'self' else [-m['offset'][0], m['offset'][1]]
        cy = 40 + n * ROW + 120
        cx = 900 - 120 - BW // 2 - 40 if side == 'self' else 120 + BW // 2 + 40
        av = (900 - 110, cy - 70) if side == 'self' else (30, cy - 70)
        d.ellipse([av[0], av[1], av[0] + 80, av[1] + 80], fill=(120, 140, 170, 255))
        d.text((cx - BW // 2 if side == 'other' else cx + BW // 2 - 200, cy - BH // 2 - 46), f'{cn} · ID {tid}', font=f_name,
               fill=(230, 230, 230, 255))
        # 原生气泡本体（被铭牌盖住；露出来说明 expand 不够）
        bub = (140, 220, 120, 255) if side == 'self' else (245, 245, 245, 255)
        d.rounded_rectangle([cx - BW // 2, cy - BH // 2, cx + BW // 2, cy + BH // 2], 14, fill=bub)
        w, h = BW + m['expand'][0], BH + m['expand'][1]
        plate = slice9(im, border, w, h)
        canvas.alpha_composite(plate, (int(cx - w / 2 + ox), int(cy - h / 2 - oy)))
        d.text((cx - BW // 2 + 34, cy - 16), MSG, font=f_msg, fill=(255, 255, 255, 255))
    canvas.convert('RGB').save(out_path)


def mock_map(sets, metrics, out_path):
    """大地图名条：名字区 240×50，框 = 名字区 + padding（竖直 ×0.6，同 NameplateDeco.MAP_VERTICAL_TIGHTEN）。"""
    NW, NH, ROW = 240, 50, 130
    canvas = Image.new('RGBA', (560, 30 + ROW * len(sets)), (58, 92, 120, 255))
    d = ImageDraw.Draw(canvas)
    f = font(24)
    for n, (k, tid, cn) in enumerate(sets):
        m = metrics[str(tid)]
        x, y, z, w_ = m['map_border']
        pad = (x, y * 0.6, z, w_ * 0.6)
        im = Image.open(os.path.join(OUT, f'NP_{tid}_map.png')).convert('RGBA')
        fw, fh = int(NW + pad[0] + pad[2]), int(NH + pad[1] + pad[3])
        # 0.6 收紧时九宫格固定区按比例压（Unity 规则：目标小于 border 和时等比缩固定区）
        k_y = min(1.0, fh / (y + w_))
        b = [x, int(y * k_y), z, int(w_ * k_y)]
        src = im if k_y >= 1 else im.resize((im.width, max(1, int(im.height * k_y))), Image.LANCZOS)
        plate = slice9(src, b, fw, fh)
        cx, cy = 280, 30 + n * ROW + 55
        canvas.alpha_composite(plate, (int(cx - NW / 2 - pad[0]), int(cy - NH / 2 - pad[3])))
        d.text((cx - NW / 2 + 20, cy - 15), f'[GLD] Captain{tid}', font=f, fill=(255, 255, 255, 255))
        d.text((10, cy - 50), str(tid), font=font(16), fill=(255, 255, 255, 200))
    canvas.convert('RGB').save(out_path)


if __name__ == '__main__':
    SPEC, OUT = sys.argv[1], sys.argv[2]
    spec = json.load(open(SPEC, encoding='utf-8'))
    MSG = spec.get('msg', MSG)
    os.makedirs(OUT, exist_ok=True)
    TIERS = [(s, s['id'], s['name']) for s in spec['sets']]
    metrics = {}
    for s, tid, cn in TIERS:
        self_im = fit_h(trim(Image.open(s['self_src']).convert('RGBA')), SELF_H)
        map_im = fit_h(trim(Image.open(s['map_src']).convert('RGBA')), MAP_H)
        self_im.save(os.path.join(OUT, f'NP_{tid}_self.png'), optimize=True)
        self_im.transpose(Image.FLIP_LEFT_RIGHT).save(os.path.join(OUT, f'NP_{tid}_other.png'), optimize=True)
        map_im.save(os.path.join(OUT, f'NP_{tid}_map.png'), optimize=True)
        ms, mm = measure(self_im, True, s.get('tail_rule', 'tip')), measure(map_im, False)
        metrics[str(tid)] = dict(name=cn, self_size=ms['size'], self_border=ms['border'], self_stretch=ms['stretch'],
                                 expand=ms['expand'], offset=ms['offset'], map_size=mm['size'], map_border=mm['border'],
                                 map_stretch=mm['stretch'])
        print(tid, cn, 'self', ms['size'], 'border', ms['border'], 'expand', ms['expand'], 'offset', ms['offset'],
              '| map', mm['size'], 'border', mm['border'])
    json.dump(metrics, open(os.path.join(OUT, 'nameplate_metrics.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    mock_chat(TIERS, metrics, 'self', os.path.join(OUT, '_模拟_聊天_self.png'))
    mock_chat(TIERS, metrics, 'other', os.path.join(OUT, '_模拟_聊天_other.png'))
    mock_map(TIERS, metrics, os.path.join(OUT, '_模拟_大地图_map.png'))
    print('ok', OUT)
