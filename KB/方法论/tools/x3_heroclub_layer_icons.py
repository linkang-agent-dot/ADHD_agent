# -*- coding: utf-8 -*-
r"""女仆俱乐部专属互动：绿幕「图标 sheet」→ 落库件（层按钮图标 img_club_interact_{层}_{角色}.png / 信物道具图标 icon_global_{角色}_token_{层}.png）。

为什么：哈妮/露娜（2026-10-10）的做法＝gpt 出一张绿幕 sheet，再本地切格抠绿；层按钮＝现役默认环（drink 紫环 / whisper 金环 / intimate 彩虹环）
把中间默认金色线稿换成角色专属线稿，环本身不重画（三层颜色等级保持一致）。
  glyphs <sheet> <cols> <rows> <outdir> <name1,name2,...>   切格抠绿，存 <name>.png（透明，裁到内容）
  ring <默认环.png> <线稿.png> <输出.png> [--box 104]          默认环中间线稿 inpaint 抹掉后贴新线稿（256x256）
  token <sheet> <cols> <rows> <outdir> <name1,...> [--h 232]  信物：切格抠绿→高约 232 居中到 256x256 透明
"""
import sys, os
import numpy as np, cv2
from PIL import Image


def key(rgb):
    a = rgb.astype(np.int32)  # ☠int16 会在 (d-25)*255 溢出，深红被误抠成透明
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    d = g - np.maximum(r, b)              # 绿色优势
    alpha = np.clip(255 - (d - 25) * 255 / 60, 0, 255).astype(np.uint8)
    out = a.copy()
    m = np.maximum(r, b)
    out[..., 1] = np.where(g > m, m, g)   # despill：绿通道不高于 max(r,b)
    return np.dstack([out.astype(np.uint8), alpha])


def cells(sheet, cols, rows):
    im = np.array(Image.open(sheet).convert("RGB"))
    h, w = im.shape[:2]
    for j in range(rows):
        for i in range(cols):
            c = im[j * h // rows:(j + 1) * h // rows, i * w // cols:(i + 1) * w // cols]
            rgba = key(c)
            ys, xs = np.where(rgba[..., 3] > 40)
            yield Image.fromarray(rgba).crop((xs.min() - 4, ys.min() - 4, xs.max() + 5, ys.max() + 5))


def fit(im, bw, bh, canvas=256):
    s = min(bw / im.width, bh / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    c = Image.new("RGBA", (canvas, canvas), (0, 0, 0, 0))
    c.alpha_composite(im, ((canvas - im.width) // 2, (canvas - im.height) // 2))
    return c


def main():
    cmd = sys.argv[1]
    if cmd in ("glyphs", "token"):
        sheet, cols, rows, out, names = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], sys.argv[6].split(",")
        hh = int(sys.argv[sys.argv.index("--h") + 1]) if "--h" in sys.argv else 232
        os.makedirs(out, exist_ok=True)
        for im, n in zip(cells(sheet, cols, rows), names):
            if cmd == "token":
                im = fit(im, 210, hh)
            p = os.path.join(out, n + ".png"); im.save(p); print(p, im.size)
    elif cmd == "ring":
        ring, glyph, out = sys.argv[2], sys.argv[3], sys.argv[4]
        box = int(sys.argv[sys.argv.index("--box") + 1]) if "--box" in sys.argv else 104
        r = np.array(Image.open(ring).convert("RGBA"))
        rgb = r[..., :3].copy()
        yy, xx = np.mgrid[:256, :256]
        disc = (yy - 128) ** 2 + (xx - 128) ** 2 <= 74 ** 2
        bright = rgb.max(axis=2) > 80
        mask = (disc & bright).astype(np.uint8) * 255
        mask = cv2.dilate(mask, np.ones((5, 5), np.uint8))
        rgb = cv2.inpaint(rgb, mask, 7, cv2.INPAINT_TELEA)
        base = Image.fromarray(np.dstack([rgb, r[..., 3]]))
        g = Image.open(glyph).convert("RGBA")
        base.alpha_composite(fit(g, box, box))
        base.save(out); print(out)


if __name__ == "__main__":
    main()
