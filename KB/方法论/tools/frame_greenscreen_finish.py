# -*- coding: utf-8 -*-
"""互动边框绿幕原图 → 1000x1600 RGBA 成品（贴边框专用，不裁边）。

用法：python frame_greenscreen_finish.py <raw.png> <out.png> [--size 1000x1600]

步骤：①软色键：绿色主导度 g-max(r,b) 越高越透明（#00FF00 全透，边缘半透平滑）；
②去溢色：g 压到 max(r,b)；③直接非等比缩放到目标尺寸（禁止裁边，裁边会把贴边外缘裁掉）；
④自检打印：外缘 12px 不透明率（要 ≥90%）、中心 60% 透明率（要 ≥98%）、头部区（高 5~15%/宽 30~70%）透明率。
见 memory feedback_heroclub_interact_frame_format。
"""
import argparse
import numpy as np
from PIL import Image


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src')
    ap.add_argument('dst')
    ap.add_argument('--size', default='1000x1600')
    a = ap.parse_args()
    w, h = [int(x) for x in a.size.split('x')]
    px = np.array(Image.open(a.src).convert('RGB')).astype(float)
    r, g, b = px[..., 0], px[..., 1], px[..., 2]
    dom = g - np.maximum(r, b)
    alpha = 1 - np.clip((dom - 30) / 90, 0, 1)
    g2 = np.where(dom > 0, np.maximum(r, b), g)
    out = np.dstack([r, g2, b, alpha * 255]).clip(0, 255).astype(np.uint8)
    im = Image.fromarray(out, 'RGBA').resize((w, h), Image.LANCZOS)
    im.save(a.dst)
    al = np.array(im)[:, :, 3]
    edge = np.concatenate([al[:12].ravel(), al[-12:].ravel(), al[:, :12].ravel(), al[:, -12:].ravel()])
    c = al[int(h * .2):int(h * .8), int(w * .2):int(w * .8)]
    head = al[int(h * .05):int(h * .15), int(w * .3):int(w * .7)]
    print('%s 外缘不透明 %.0f%% | 中心透明 %.1f%% | 头部区透明 %.0f%%' % (a.dst.split('/')[-1], (edge > 200).mean() * 100, (c < 10).mean() * 100, (head < 10).mean() * 100))


if __name__ == '__main__':
    main()
