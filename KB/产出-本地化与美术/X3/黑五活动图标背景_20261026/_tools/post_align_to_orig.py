# -*- coding: utf-8 -*-
"""黑五活动图标/背景候选后处理：对齐万圣原件规格。
icon : 品红幕抠图(与外缘连通) + 软边 + 去品红溢色 + trim + 按原件 alpha bbox 等比缩放居中 -> 124x136 RGBA
bg   : 拉伸到 540x500（构图贴边件按记忆规则拉伸不裁切）+ 复制原件 alpha（底部渐隐带）
pre  : 品红抠图 + 按原件 bbox(984x659, 底对齐) 等比缩放 -> 984x672 RGBA
用法: python post.py <raw.png> <kind> <orig.png> <out.png>
"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage


def key_magenta(img):
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    d = np.sqrt((R - 255) ** 2 + G ** 2 + (B - 255) ** 2)
    strong = d < 90
    lab, _ = ndimage.label(strong)
    border = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    border = border[border > 0]
    bg = np.isin(lab, border)
    # 内部封闭品红块（被主体包住的背景洞）也去掉：大面积且非常纯的才算
    # 主体缝隙里透出的品红（麦穗/丝带间隙）＝背景，一并去掉
    pocket = (d < 75) & ~bg
    lab2, n2 = ndimage.label(pocket)
    if n2:
        sizes = ndimage.sum(np.ones_like(d), lab2, range(1, n2 + 1))
        keep = np.zeros(n2 + 1, bool)
        keep[1:] = sizes > 12
        bg |= keep[lab2]
    band = ndimage.binary_dilation(bg, iterations=3) & ~bg
    alpha = np.full(d.shape, 255.0)
    alpha[bg] = 0
    t = np.clip((d - 90) / (200 - 90), 0, 1)
    alpha[band] = np.minimum(255, 255 * t[band])
    # despill：品红溢色 = R、B 同时高于 G
    s = np.clip(np.minimum(R, B) - G, 0, None)
    m = band | (alpha < 255)
    R2, B2 = R.copy(), B.copy()
    R2[m] -= s[m]
    B2[m] -= s[m]
    out = np.dstack([np.clip(R2, 0, 255), G, np.clip(B2, 0, 255), alpha]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def abbox(im, thr=16):
    return im.getchannel("A").point(lambda v: 255 if v > thr else 0).getbbox()


def fit_into(cut, canvas_size, box, anchor="center"):
    cut = cut.crop(abbox(cut))
    bw, bh = box[2] - box[0], box[3] - box[1]
    sc = min(bw / cut.width, bh / cut.height)
    nw, nh = max(1, round(cut.width * sc)), max(1, round(cut.height * sc))
    small = cut.convert("RGBa").resize((nw, nh), Image.LANCZOS).convert("RGBA")
    canvas = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
    x = box[0] + (bw - nw) // 2
    y = box[1] + (bh - nh) // 2 if anchor == "center" else box[3] - nh
    canvas.paste(small, (x, y), small)
    return canvas


def main(raw, kind, orig, out):
    src = Image.open(raw)
    o = Image.open(orig)
    if kind == "icon":
        res = fit_into(key_magenta(src), o.size, abbox(o), "center")
    elif kind == "pre":
        cut = src.convert("RGBA") if src.mode == "RGBA" and src.getchannel("A").getextrema()[0] < 255 else key_magenta(src)
        res = fit_into(cut, o.size, abbox(o), "bottom")
    elif kind == "bg":
        rgb = src.convert("RGB").resize(o.size, Image.LANCZOS)
        res = rgb.convert("RGBA")
        res.putalpha(o.getchannel("A"))
    else:
        raise SystemExit("kind?")
    res.save(out, optimize=True)
    b = abbox(res)
    print(out, res.size, res.mode, "bbox", b, "orig_bbox", abbox(o))


if __name__ == "__main__":
    main(*sys.argv[1:5])
