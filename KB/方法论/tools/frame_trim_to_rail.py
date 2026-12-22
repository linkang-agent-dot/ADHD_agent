# -*- coding: utf-8 -*-
"""互动边框「贴边」修正：裁掉框线外侧的深色空边带，让第一道亮框线直接顶到画布边缘，再缩回原尺寸。

用法：python frame_trim_to_rail.py <in.png> <out.png> [--lum 50] [--keep 3] [--max 90]

为什么：AI 出的框常在最外圈留 20~40px 深色空带，第一道金/银框线在里面 ⇒ 实机上框线和标题栏/返回栏/屏幕边之间
隔一条暗缝，用户判「不贴边」（2026-10-12 万圣框）。
判据：从每条边往里扫，取中段（避开四角装饰）平均亮度首次 > --lum 的位置＝框线外沿，保留 --keep px 后裁掉外侧；
每边最多裁 --max px（防误判吃进图案）。打印每边裁了多少和宽高比变化。
"""
import argparse
import numpy as np
from PIL import Image


def first_bright(profile, lum, cap):
    for i, v in enumerate(profile[:cap]):
        if v > lum:
            return i
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src')
    ap.add_argument('dst')
    ap.add_argument('--lum', type=float, default=50)
    ap.add_argument('--keep', type=int, default=3)
    ap.add_argument('--max', type=int, default=90)
    a = ap.parse_args()
    im = Image.open(a.src).convert('RGBA')
    px = np.array(im).astype(float)
    h, w = px.shape[:2]
    lum = px[..., :3].mean(2) * (px[..., 3] / 255)
    rows, cols = slice(int(h * .3), int(h * .7)), slice(int(w * .3), int(w * .7))
    L = first_bright(lum[rows, :].mean(0), a.lum, a.max)
    R = first_bright(lum[rows, ::-1].mean(0), a.lum, a.max)
    T = first_bright(lum[:, cols].mean(1), a.lum, a.max)
    B = first_bright(lum[::-1, cols].mean(1), a.lum, a.max)
    cut = [max(0, v - a.keep) for v in (L, T, R, B)]
    box = (cut[0], cut[1], w - cut[2], h - cut[3])
    out = im.crop(box).resize((w, h), Image.LANCZOS)
    out.save(a.dst)
    bw, bh = box[2] - box[0], box[3] - box[1]
    print('%s 裁 L%d T%d R%d B%d | 宽高比 %.3f→%.3f' % (a.dst.replace(chr(92), '/').split('/')[-1], cut[0], cut[1], cut[2], cut[3], bw / bh, w / h))


if __name__ == '__main__':
    main()
