"""EDIT 式 AI 修图后，把被烤成白色的「底部透明渐隐」还原成真透明。

场景：活动背景图（如 540x500 RGBA）底部本来是 alpha 渐隐；喂给 gpt 做 EDIT（去人物等）后，
输出是不透明 RGB，原来的渐隐被烤成了白色。本工具：
  1. 输出图等比缩放 + 居中裁到原图尺寸；
  2. 按行亮度估算「被白色混进去的比例」并反解出原色（只处理 --fade-start 以下的行）；
  3. 直接套用原图的 alpha 通道。
再导一张深色底预览（游戏里背景下面是深色界面）供目检。

用法：
  python x3_restore_alpha_fade.py --src 原图.png --edited AI输出.png --out 结果.png [--fade-start 330] [--preview 预览.jpg]
--fade-start：原图 alpha 开始下降的行（不传则自动取原图 alpha 首次 <250 的行再往上 10 行）。
首用：2026-10-14 万圣航海累充背景 halloween_bg_7 去人物。
"""
import argparse

import numpy as np
from PIL import Image


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', required=True)
    ap.add_argument('--edited', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--fade-start', type=int, default=0)
    ap.add_argument('--preview', default='')
    a = ap.parse_args()

    src = Image.open(a.src).convert('RGBA')
    W, H = src.size
    alpha = np.array(src.split()[3]).astype(float)
    if not a.fade_start:
        rows = np.where(alpha.mean(axis=1) < 250)[0]
        a.fade_start = max(0, int(rows[0]) - 10) if len(rows) else H

    im = Image.open(a.edited).convert('RGB')
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    c = np.array(im.crop((x, y, x + W, y + H))).astype(float)

    m = c.mean(axis=(1, 2))
    y0 = min(a.fade_start, H - 1)
    base = m[max(0, y0 - 20):y0].mean() if y0 > 0 else m.mean()
    k = np.clip((255 - m) / max(1e-3, 255 - base), 0.02, 1.0)
    k[:y0] = 1.0
    rgb = np.clip((c - 255 * (1 - k)[:, None, None]) / k[:, None, None], 0, 255)
    out = Image.fromarray(np.dstack([rgb, alpha]).astype(np.uint8), 'RGBA')
    out.save(a.out)
    print(f'saved {a.out} {out.size} fade_start={a.fade_start}')

    if a.preview:
        p = Image.new('RGBA', (W, H), (40, 30, 25, 255))
        p.alpha_composite(out)
        p.convert('RGB').save(a.preview, quality=88)
        print('preview', a.preview)


if __name__ == '__main__':
    main()
