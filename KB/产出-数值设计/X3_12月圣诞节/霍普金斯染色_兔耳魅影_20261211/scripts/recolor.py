"""霍普金斯 103401 兔耳魅影 → 圣诞染色（像素级换色，线稿/构图/alpha 一位不动）。
蓝色外套/腰带 → 绯红（方案 B，12-11）；白色连体衣、金色配饰、皮肤、头发不动。三张图（立绘/英雄卡/头像）用同一套规则，天然对齐。
用法：python recolor.py <in.png> <out.png> [--debug mask.png]
"""
import sys, numpy as np
from PIL import Image
import colorsys

def rgb2hsv(a):
    r, g, b = [a[..., i] / 255.0 for i in range(3)]
    mx = np.max(a[..., :3], axis=-1) / 255.0; mn = np.min(a[..., :3], axis=-1) / 255.0
    d = mx - mn
    h = np.zeros_like(mx)
    m = d > 1e-6
    rc = np.where(m, (mx - r) / np.where(m, d, 1), 0); gc = np.where(m, (mx - g) / np.where(m, d, 1), 0); bc = np.where(m, (mx - b) / np.where(m, d, 1), 0)
    h = np.where(mx == r, bc - gc, np.where(mx == g, 2.0 + rc - bc, 4.0 + gc - rc))
    h = (h / 6.0) % 1.0
    s = np.where(mx > 0, d / np.where(mx > 0, mx, 1), 0)
    return h * 360, s, mx

def smooth(x, lo, hi):
    return np.clip((x - lo) / (hi - lo), 0, 1)

def main(src, dst, dbg=None):
    im = np.array(Image.open(src).convert('RGBA')).astype(np.float32)
    h, s, v = rgb2hsv(im)
    lum = (0.299 * im[..., 0] + 0.587 * im[..., 1] + 0.114 * im[..., 2]) / 255.0
    # 蓝色外套：色相 190~250，饱和度 >0.25
    blue = smooth(s, 0.18, 0.35) * (1 - smooth(np.abs(((h - 222) + 180) % 360 - 180), 28, 42))
    # 白色连体衣：低饱和、偏冷或中性（皮肤是暖色、饱和更高），亮度不太低
    warm = 1 - smooth(np.abs(((h - 25) + 180) % 360 - 180), 20, 40)   # 皮肤/金发色相
    white = (1 - smooth(s, 0.07, 0.16)) * smooth(v, 0.35, 0.55) * (1 - warm * smooth(s, 0.03, 0.08))
    white = white * (1 - blue)
    out = im.copy()
    # 方案 B（12-11）：蓝色外套/腰带 → 绯红，白色连体衣保留（红白圣诞配色）。只动蓝色区，白衣与皮肤不碰。
    # 绯红按原蓝色的 HSV 明度映射，保留原有明暗与高光；目标色 #B3121B，高光向 #E0454C 过渡。
    vv = v
    dark = np.array([110, 8, 16], np.float32); mid = np.array([179, 18, 27], np.float32); hi = np.array([236, 92, 96], np.float32)
    t = np.clip(vv, 0, 1)[..., None]
    crim = np.where(t < 0.6, dark + (mid - dark) * (t / 0.6), mid + (hi - mid) * ((t - 0.6) / 0.4))
    out[..., :3] = out[..., :3] * (1 - blue[..., None]) + crim * blue[..., None]
    white = blue * 0  # 调试图只看蓝区
    Image.fromarray(out.astype(np.uint8), 'RGBA').save(dst)
    if dbg:
        m = np.stack([white * 255, blue * 255, np.zeros_like(white)], -1).astype(np.uint8)
        Image.fromarray(m).save(dbg)

if __name__ == '__main__':
    a = sys.argv[1:]
    dbg = a[a.index('--debug') + 1] if '--debug' in a else None
    main(a[0], a[1], dbg)
