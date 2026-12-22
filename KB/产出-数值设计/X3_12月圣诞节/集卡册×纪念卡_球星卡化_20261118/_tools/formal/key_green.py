# -*- coding: utf-8 -*-
"""绿幕(#00B140)实底 AI 原件 → 透明 PNG（确定性抠图，不走 remove_background，金色细花纹不吃边）。
算法：greenness = G - max(R,B)；>HI 全透明，<LO 不透明，中间线性软边；再去绿溢（G 压到 max(R,B)+小量）；裁到内容 bbox。
用法：python -X utf8 key_green.py <in.png> <out.png> [--lo 25 --hi 70 --pad 6]
"""
import argparse
import numpy as np
from PIL import Image


def key(im, lo=25, hi=70, pad=6, keep_canvas=False):
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    gn = g - np.maximum(r, b)
    alpha = np.clip(1 - (gn - lo) / (hi - lo), 0, 1)
    # 去绿溢：凡 G 高于 max(R,B) 的都压回去（金色 G 本就 ≤ R，不受影响）
    g2 = np.minimum(g, np.maximum(r, b) + 4)
    out = np.dstack([r, g2, b, alpha * 255]).clip(0, 255).astype(np.uint8)
    res = Image.fromarray(out, "RGBA")
    if keep_canvas:
        return res
    bb = res.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
    if bb:
        bb = (max(0, bb[0] - pad), max(0, bb[1] - pad), min(res.width, bb[2] + pad), min(res.height, bb[3] + pad))
        res = res.crop(bb)
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--lo", type=float, default=25); ap.add_argument("--hi", type=float, default=70)
    ap.add_argument("--pad", type=int, default=6); ap.add_argument("--keep-canvas", action="store_true")
    a = ap.parse_args()
    r = key(Image.open(a.inp), a.lo, a.hi, a.pad, a.keep_canvas)
    r.save(a.out, optimize=True)
    A = np.asarray(r.getchannel("A"))
    print("OK", a.out, r.size, f"透明 {np.mean(A < 8):.1%} 半透明 {np.mean((A >= 8) & (A < 248)):.1%}")
