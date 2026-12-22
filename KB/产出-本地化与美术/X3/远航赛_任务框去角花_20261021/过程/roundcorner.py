"""方框四角改圆角：沿 1/4 圆弧把边框截面（取上边、左边中段的从外到内一条像素）按角度混合扫过去；
深度超过边框实宽的部分用本行底色（行中段中位数）；圆弧外侧透明。输入应是已去角花的图。
用法：python roundcorner.py <in> <out> <圆角半径r> <边框实宽FE>"""
import math
import sys
import numpy as np
from PIL import Image, ImageOps


def round_tl(img, r, FE):
    a = np.array(img).astype(np.float32); H, W = a.shape[:2]
    top = a[:, W // 2]          # 上边截面：第 d 行
    left = a[H // 2, :]         # 左边截面：第 d 列
    base = np.median(a[:, W // 4: W * 3 // 4], axis=1)
    out = a.copy()
    for y in range(r):
        for x in range(r):
            dx, dy = r - x - 0.5, r - y - 0.5
            dist = math.hypot(dx, dy)
            depth = r - dist
            if depth < 0:
                out[y, x] = 0
                continue
            w = math.atan2(dy, dx) / (math.pi / 2)        # 1=靠上边方向, 0=靠左边方向
            d0 = int(depth); f = depth - d0
            if d0 + 1 < FE:
                pt = top[d0] * (1 - f) + top[d0 + 1] * f
                pl = left[d0] * (1 - f) + left[d0 + 1] * f
                out[y, x] = pt * w + pl * (1 - w)
            else:
                out[y, x] = base[y]
            if depth < 1:                                   # 外沿 1px 抗锯齿
                out[y, x, 3] *= depth
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def run(path, dst, r, FE):
    im = Image.open(path).convert('RGBA')
    for f in (lambda i: i, ImageOps.mirror, ImageOps.flip, lambda i: ImageOps.flip(ImageOps.mirror(i))):
        im = f(round_tl(f(im), r, FE))
    im.save(dst)


if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
