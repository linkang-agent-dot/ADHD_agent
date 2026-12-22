# -*- coding: utf-8 -*-
"""互动边框（HeroSkin.DK_InteractBackground，1000x1600 镂空框）补「实底外圈」。

用法：python frame_solid_rim.py <in.png> <out.png> --color R,G,B [--rim 40] [--fade 24] [--under-rail 8]

为什么：现役凌霜/柳柳/霍普金斯三张框最外圈都是 100% 不透明的深色实底（37~60px），
CG 被装进一张「卡」里；AI 出的框外圈是透明的，CG 从框外漏出来，看着乱且显重（2026-10-12 万圣框用户指出）。
做法：每边实底宽 = max(--rim, 该边框线位置 + --under-rail)（框线＝整列/整行不透明 >50% 的第一处，
保证实底一直铺到框线下面、不留缝），向内再接 --fade px 线性渐隐；原框叠在实底之上。
"""
import argparse
import numpy as np
from PIL import Image


def rail(a, axis, rev):
    prof = (a > 128).mean(axis=axis)
    if rev:
        prof = prof[::-1]
    for i, v in enumerate(prof):
        if v > 0.5:
            return i
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src')
    ap.add_argument('dst')
    ap.add_argument('--color', required=True, help='R,G,B 主题深色')
    ap.add_argument('--rim', type=int, default=40)
    ap.add_argument('--fade', type=int, default=24)
    ap.add_argument('--under-rail', dest='under', type=int, default=8)
    a = ap.parse_args()
    im = Image.open(a.src).convert('RGBA')
    al = np.array(im)[:, :, 3]
    h, w = al.shape
    sides = {'L': rail(al, 0, False), 'R': rail(al, 0, True), 'T': rail(al, 1, False), 'B': rail(al, 1, True)}
    widths = {k: max(a.rim, v + a.under) for k, v in sides.items()}
    yy, xx = np.mgrid[0:h, 0:w]
    # 每个像素到「实底内沿」的距离（负=在实底内）
    d = np.minimum.reduce([xx - widths['L'], (w - 1 - xx) - widths['R'], yy - widths['T'], (h - 1 - yy) - widths['B']]).astype(float)
    alpha = np.clip(1 - d / max(a.fade, 1), 0, 1)
    alpha[d <= 0] = 1
    r, g, b = [int(x) for x in a.color.split(',')]
    base = np.zeros((h, w, 4), np.uint8)
    base[..., 0], base[..., 1], base[..., 2] = r, g, b
    base[..., 3] = (alpha * 255).astype(np.uint8)
    out = Image.fromarray(base, 'RGBA')
    out.alpha_composite(im)
    out.save(a.dst)
    print('rails', sides, 'rim', widths)


if __name__ == '__main__':
    main()
