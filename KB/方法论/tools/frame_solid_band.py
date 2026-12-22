# -*- coding: utf-8 -*-
"""互动边框「做实」：把外缘到内框线之间的半透明带铺成不透明深色饰带（金丝图案叠在上面），对齐露娜 104503 那种实饰带。

用法：python frame_solid_band.py <in.png> <out.png> [--scan 110] [--thr 150] [--pad 2] [--min 0] [--darken 0.55]

做法：每条边在中段（避开四角）求 alpha 剖面，取扫描范围内最靠里的 alpha>thr 位置＝内框线；
该边实带宽 = max(内框线 + pad, --min)；实带颜色＝该图最外 12px 的平均色（框自己的底色）；原图叠在实带之上。
为什么：AI 出的细框只有最外 ~20px 实、中间半透明（alpha 15~25%），实机显虚；用户 2026-10-12：「露娜的框很棒，其他的框可以实一些」。
"""
import argparse
import numpy as np
from PIL import Image


def inner_rail(profile, scan, thr):
    idx = [i for i, v in enumerate(profile[:scan]) if v > thr]
    return max(idx) if idx else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src')
    ap.add_argument('dst')
    ap.add_argument('--scan', type=int, default=110)
    ap.add_argument('--thr', type=float, default=150)
    ap.add_argument('--pad', type=int, default=2)
    ap.add_argument('--min', type=int, default=0)
    ap.add_argument('--darken', type=float, default=0.55, help='底色乘数（外缘均色混了金/银线会偏亮，露娜饰带≈亮度35）')
    a = ap.parse_args()
    im = Image.open(a.src).convert('RGBA')
    px = np.array(im)
    h, w = px.shape[:2]
    al = px[..., 3].astype(float)
    rows, cols = slice(int(h * .3), int(h * .7)), slice(int(w * .3), int(w * .7))
    side = {'L': inner_rail(al[rows, :].mean(0), a.scan, a.thr), 'R': inner_rail(al[rows, ::-1].mean(0), a.scan, a.thr),
            'T': inner_rail(al[:, cols].mean(1), a.scan, a.thr), 'B': inner_rail(al[::-1, cols].mean(1), a.scan, a.thr)}
    wid = {k: max(v + a.pad, a.min) for k, v in side.items()}
    edge = np.concatenate([px[:12].reshape(-1, 4), px[-12:].reshape(-1, 4), px[:, :12].reshape(-1, 4), px[:, -12:].reshape(-1, 4)])
    col = (edge[edge[:, 3] > 200][:, :3].mean(0) * a.darken).clip(0, 255).astype(np.uint8)
    yy, xx = np.mgrid[0:h, 0:w]
    band = (xx < wid['L']) | (xx >= w - wid['R']) | (yy < wid['T']) | (yy >= h - wid['B'])
    base = np.zeros((h, w, 4), np.uint8)
    base[band, :3] = col
    base[band, 3] = 255
    out = Image.fromarray(base, 'RGBA')
    out.alpha_composite(im)
    out.save(a.dst)
    print('%s 内框线 %s → 实带 %s 色 %s' % (a.dst.replace(chr(92), '/').split('/')[-1], side, wid, tuple(int(c) for c in col)))


if __name__ == '__main__':
    main()
