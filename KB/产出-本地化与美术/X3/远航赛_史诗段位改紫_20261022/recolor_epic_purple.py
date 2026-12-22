# -*- coding: utf-8 -*-
"""公会远航赛 史诗段位 冰蓝 → 紫（10-22 用户「史诗应该是紫色，换一下资源」；品质色惯例 史诗=紫）
用法：python recolor_epic_purple.py <ActvGuildRegatta 图目录> <输出目录>
- img_regatta_league_4.png（段位徽章 160）：蓝青色相 → 紫；中心船徽（各段位共用的蓝帆+海）用圆形遮罩保护不改
- img_regatta_league_banner_4.png（主界面段位横幅 1080x460）：整张蓝青 → 紫
做法：HSV 色相平移，只动 色相∈[170°,250°] 且饱和度>0.12 的像素，明度/透明度不动；银白高光（低饱和）保留 ⇒ 质感同原图
"""
import os
import sys
import numpy as np
from PIL import Image

TARGET_HUE = 280.0   # 紫


def recolor(img, protect=None):
    a = np.asarray(img.convert('RGBA')).astype(np.float32) / 255.0
    rgb, al = a[..., :3], a[..., 3:]
    mx, mn = rgb.max(-1), rgb.min(-1)
    d = mx - mn
    s = np.where(mx > 0, d / np.maximum(mx, 1e-6), 0)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    h = np.zeros_like(mx)
    m = d > 1e-6
    hr = (mx == r) & m
    hg = (mx == g) & m & ~hr
    hb = m & ~hr & ~hg
    h[hr] = ((g - b)[hr] / d[hr]) % 6
    h[hg] = (b - r)[hg] / d[hg] + 2
    h[hb] = (r - g)[hb] / d[hb] + 4
    h = h * 60.0
    sel = (h >= 170) & (h <= 250) & (s > 0.12)
    if protect is not None:
        sel &= ~protect
    # 色相整体平移（保留原图内部的色相起伏）：蓝中心 ~205° → 280°
    nh = np.where(sel, (h + (TARGET_HUE - 205.0)) % 360, h)
    v = mx
    c = v * s
    x = c * (1 - np.abs((nh / 60.0) % 2 - 1))
    z = np.zeros_like(c)
    k = (nh // 60).astype(int) % 6
    rr = np.choose(k, [c, x, z, z, x, c])
    gg = np.choose(k, [x, c, c, x, z, z])
    bb = np.choose(k, [z, z, x, c, c, x])
    mm = v - c
    out = np.stack([rr + mm, gg + mm, bb + mm], -1)
    out = np.where(sel[..., None], out, rgb)
    res = np.concatenate([out, al], -1)
    return Image.fromarray((np.clip(res, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA')


def main():
    src, dst = sys.argv[1], sys.argv[2]
    os.makedirs(dst, exist_ok=True)
    medal = Image.open(os.path.join(src, 'img_regatta_league_4.png'))
    w, h = medal.size
    yy, xx = np.mgrid[0:h, 0:w]
    # 中心船徽（蓝帆 + 船下浪花，各段位共用）：竖椭圆保护，横向收窄避开盾内沿那圈青边（v2 圆形会把内沿也保护住）
    protect = ((xx - w * 0.5) / (w * 0.17)) ** 2 + ((yy - h * 0.53) / (h * 0.25)) ** 2 < 1
    recolor(medal, protect).save(os.path.join(dst, 'img_regatta_league_4.png'))
    recolor(Image.open(os.path.join(src, 'img_regatta_league_banner_4.png'))).save(os.path.join(dst, 'img_regatta_league_banner_4.png'))
    print('ok ->', dst)


if __name__ == '__main__':
    main()
