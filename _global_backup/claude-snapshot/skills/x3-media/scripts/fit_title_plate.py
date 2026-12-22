# -*- coding: utf-8 -*-
"""横向长条框(头衔框/title plate)收尾：抠好的 RGBA → 752x192 画布正中，并自查。

配套 references/type-uiframe.md 的「★横向长条框比例陷阱」段。
缩放走 premultiplied alpha（RGB 各通道独立缩会把透明像素的黑渗进边缘 → 暗边光晕）。

用法:
  python fit_title_plate.py <in.rgba.png> <out.png> [canvas_w] [canvas_h] [pad_x] [pad_y]
默认 752 192 8 3  （736x186 安全框）
"""
import sys
import numpy as np
from PIL import Image


def crop_bbox(rgba):
    ys, xs = np.where(rgba[..., 3] > 8)
    return rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def scale_premul(rgba, tw, th):
    a = rgba[..., 3:4] / 255.0
    pre = np.concatenate([rgba[..., :3] * a, rgba[..., 3:4]], axis=2).astype(np.float32)
    im = Image.fromarray(np.clip(pre, 0, 255).astype(np.uint8), "RGBA")
    im = im.resize((tw, th), Image.LANCZOS)
    o = np.array(im, dtype=np.float32)
    af = o[..., 3:4] / 255.0
    rgb = np.where(af > 1e-4, o[..., :3] / np.maximum(af, 1e-4), 0.0)
    return np.concatenate([np.clip(rgb, 0, 255), o[..., 3:4]], axis=2).astype(np.uint8)


def main():
    src, dst = sys.argv[1], sys.argv[2]
    CW = int(sys.argv[3]) if len(sys.argv) > 3 else 752
    CH = int(sys.argv[4]) if len(sys.argv) > 4 else 192
    PX = int(sys.argv[5]) if len(sys.argv) > 5 else 8
    PY = int(sys.argv[6]) if len(sys.argv) > 6 else 3

    rgba = np.array(Image.open(src).convert("RGBA"), dtype=np.float32)
    art = crop_bbox(rgba)
    H, W = art.shape[:2]
    sw, sh = CW - 2 * PX, CH - 2 * PY
    s = min(sw / W, sh / H)
    tw, th = max(1, int(round(W * s))), max(1, int(round(H * s)))
    fit = scale_premul(art, tw, th)

    canvas = np.zeros((CH, CW, 4), dtype=np.uint8)
    ox, oy = (CW - tw) // 2, (CH - th) // 2
    canvas[oy:oy + th, ox:ox + tw] = fit
    Image.fromarray(canvas, "RGBA").save(dst)

    im = Image.open(dst).convert("RGBA")
    a = np.array(im)[..., 3]
    bb = im.split()[3].getbbox()
    print(f"src bbox      : {W}x{H} (ratio {W/H:.2f}:1)")
    print(f"out file      : {dst}")
    print(f"size          : {im.size}")
    print(f"mode          : {im.mode}")
    print(f"alpha extrema : {(int(a.min()), int(a.max()))}")
    print(f"corner alpha  : TL={a[0,0]} TR={a[0,-1]} BL={a[-1,0]} BR={a[-1,-1]}")
    print(f"art bbox      : {bb[2]-bb[0]}x{bb[3]-bb[1]} (ratio {(bb[2]-bb[0])/(bb[3]-bb[1]):.2f}:1)")
    print(f"transparent%  : {(a==0).mean()*100:.1f}%")


if __name__ == "__main__":
    main()
