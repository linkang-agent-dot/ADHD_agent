# -*- coding: utf-8 -*-
"""远航赛框体 AI 重出 → 绿幕抠图（确定性，替代 grfal remove_background）。
为什么：remove_background 把蓝色底板当背景吃掉大块（10-21 q1 实证），实底 UI 框只需抠「和外边缘连通的绿」。
做法：绿度 g = G - max(R,B)；从画布边缘 flood-fill 强绿像素 = 背景；边界 3px 内按绿度给软 alpha；去绿溢色；裁到 bbox。
用法：python chroma_cut.py <raw.png> <out_full.png> <out_small.png> <W> <H> [--nine 120]
  --nine N：九宫格缩放（等比缩到高 H，再保留左右各 N px，中段拉伸/裁到 W），用于详情面板；不给=直接等比缩到 W×H（方形格子）。
"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage


def cut(raw):
    im = np.asarray(Image.open(raw).convert('RGB')).astype(np.float32)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    gr = g - np.maximum(r, b)
    strong = gr > 60
    lab, _ = ndimage.label(strong)
    border = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    bg = np.isin(lab, border[border > 0])
    near = ndimage.binary_dilation(bg, iterations=3) & ~bg
    alpha = np.ones(gr.shape, np.float32)
    alpha[bg] = 0
    soft = np.clip(1 - (gr - 10) / 50.0, 0, 1)
    alpha[near] = soft[near]
    # 去溢色：边缘带 G 不超过 max(R,B)
    band = ndimage.binary_dilation(bg, iterations=6) & ~bg
    g2 = np.where(band, np.minimum(g, np.maximum(r, b)), g)
    out = np.dstack([r, g2, b, alpha * 255]).clip(0, 255).astype(np.uint8)
    ys, xs = np.where(alpha > 0.02)
    return Image.fromarray(out, 'RGBA').crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))


def nine(im, W, H, n):
    w = round(im.width * H / im.height)
    im = im.resize((w, H), Image.LANCZOS)
    left, right, mid = im.crop((0, 0, n, H)), im.crop((w - n, 0, w, H)), im.crop((n, 0, w - n, H))
    mid = mid.resize((W - 2 * n, H), Image.LANCZOS)
    o = Image.new('RGBA', (W, H))
    o.paste(left, (0, 0)); o.paste(mid, (n, 0)); o.paste(right, (W - n, 0))
    return o


if __name__ == '__main__':
    raw, full, small, W, H = sys.argv[1:6]
    W, H = int(W), int(H)
    im = cut(raw)
    im.save(full)
    if '--nine' in sys.argv:
        sm = nine(im, W, H, int(sys.argv[sys.argv.index('--nine') + 1]))
    else:
        sm = im.resize((W, H), Image.LANCZOS)
    sm.save(small)
    a = np.asarray(sm)[..., 3]
    print(raw.split('/')[-1], 'full', im.size, '->', sm.size, 'transparent%', round((a < 10).mean() * 100, 2))
