# -*- coding: utf-8 -*-
"""内容感知横向加宽：只拉平坦的内板/横杆列，冠冕与宝石所在列保持 1:1 不变形。"""
import sys
import numpy as np
from PIL import Image

T = 60.0

def key_green(path):
    rgb = np.array(Image.open(path).convert("RGB"), dtype=np.float32)
    R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx = np.maximum(R, B)
    gexc = G - mx
    a = np.clip(1.0 - gexc / T, 0.0, 1.0) * 255.0
    G = np.where((a > 0) & (gexc > 0), mx, G)
    return np.dstack([R, G, B, a])

def crop(rgba):
    ys, xs = np.where(rgba[..., 3] > 8)
    return rgba[ys.min():ys.max()+1, xs.min():xs.max()+1]

def flatness(rgba, smooth=21):
    R, G, B, A = [rgba[..., i] for i in range(4)]
    w = A / 255.0
    lum = (0.299*R + 0.587*G + 0.114*B) * w
    d = np.abs(np.diff(lum, axis=1)) + np.abs(np.diff(A, axis=1))
    col = np.zeros(rgba.shape[1], dtype=np.float64)
    col[:-1] = d.mean(axis=0)
    col[-1] = col[-2]
    k = np.ones(smooth) / smooth
    col = np.convolve(col, k, mode="same")
    hi = np.percentile(col, 92)
    norm = np.clip(col / max(hi, 1e-6), 0, 1)
    f = (1.0 - norm) ** 2.5          # 平坦度：细节越少越大
    return f

def widen(rgba, target_w):
    H, W = rgba.shape[:2]
    extra = target_w - W
    f = flatness(rgba)
    w = f / f.sum()
    colw = 1.0 + extra * w                       # 细节列宽=1(不变形)，平坦列变宽
    edges_dst = np.concatenate([[0.0], np.cumsum(colw)])
    edges_src = np.arange(W + 1, dtype=np.float64)
    tc = np.arange(target_w) + 0.5
    sx = np.interp(tc, edges_dst, edges_src) - 0.5
    sx = np.clip(sx, 0, W - 1)
    x0 = np.floor(sx).astype(int); x1 = np.minimum(x0 + 1, W - 1)
    t = (sx - x0)[None, :, None]
    a = rgba[..., 3:4] / 255.0
    pre = np.concatenate([rgba[..., :3] * a, rgba[..., 3:4]], axis=2)
    out = pre[:, x0, :] * (1 - t) + pre[:, x1, :] * t
    af = out[..., 3:4] / 255.0
    rgb = np.where(af > 1e-4, out[..., :3] / np.maximum(af, 1e-4), 0.0)
    return np.concatenate([np.clip(rgb, 0, 255), np.clip(out[..., 3:4], 0, 255)], axis=2)

if __name__ == "__main__":
    src, dst, ratio = sys.argv[1], sys.argv[2], float(sys.argv[3])
    r = crop(key_green(src))
    H, W = r.shape[:2]
    tw = int(round(H * ratio))
    print(f"src bbox {W}x{H} (ratio {W/H:.2f}:1) -> target {tw}x{H} (ratio {ratio:.2f}:1)  extra={tw-W}px")
    o = widen(r, tw)
    Image.fromarray(o.astype(np.uint8), "RGBA").save(dst)
    print("saved", dst, o.shape)
