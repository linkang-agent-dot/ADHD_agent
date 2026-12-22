"""把 AI 出的绿幕机台配准回原版机台几何：绿幕→前景框→缩放到原版 alpha 外接框→套原版 alpha。
用法: python fit_machine.py <AI绿幕图> <原版机台png> <输出png> [边线叠图png]"""
import sys
import numpy as np
from PIL import Image, ImageFilter


def fg_mask(rgb):
    a = rgb.astype(int)
    g = (a[..., 1] > 120) & (a[..., 1] > a[..., 0] + 60) & (a[..., 1] > a[..., 2] + 60)
    return ~g


def main(src, ref, out, overlay=None):
    ai = np.asarray(Image.open(src).convert('RGB'))
    m = fg_mask(ai)
    ys, xs = np.nonzero(m[5:-5, 5:-5]); ys += 5; xs += 5
    # 用行/列前景占比去掉零星噪点
    rows = np.nonzero(m.mean(1) > 0.02)[0]; cols = np.nonzero(m.mean(0) > 0.02)[0]
    y0, y1, x0, x1 = rows.min(), rows.max() + 1, cols.min(), cols.max() + 1
    r = Image.open(ref).convert('RGBA'); ra = np.asarray(r)[..., 3]
    ry, rx = np.nonzero(ra > 10)
    by0, by1, bx0, bx1 = ry.min(), ry.max() + 1, rx.min(), rx.max() + 1
    crop = Image.fromarray(ai[y0:y1, x0:x1]).resize((bx1 - bx0, by1 - by0), Image.LANCZOS)
    canvas = Image.new('RGB', r.size, (0, 0, 0)); canvas.paste(crop, (bx0, by0))
    res = canvas.convert('RGBA'); res.putalpha(Image.fromarray(ra))
    res.save(out)
    print('ai bbox', (x0, y0, x1, y1), '-> ref bbox', (bx0, by0, bx1, by1), 'scale x %.3f y %.3f' % ((bx1 - bx0) / (x1 - x0), (by1 - by0) / (y1 - y0)))
    if overlay:
        ea = r.convert('L').filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 40 else 0)
        eb = res.convert('L').filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 40 else 0)
        Image.merge('RGB', (eb, ea, eb)).save(overlay)


if __name__ == '__main__':
    main(*sys.argv[1:5])
