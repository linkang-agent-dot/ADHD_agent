# -*- coding: utf-8 -*-
"""给横幅/头图叠金色渐变大字（带暗描边+投影），不让 AI 烤字。2026-10-23 黑五 OAP 头图首用。

用法：
  python banner_gold_text.py --in 底图.png --out 成品.png --line "UP TO:120" --line "20%:230" --line "BONUS:120"
         [--font C:\\Windows\\Fonts\\impact.ttf] [--x 0.075] [--y0 0.30] [--dy 0.22] [--width 1212]
  --line 写成「文字:字号」，可多行，从 y0 开始每行往下 dy（占图高比例）；中文用 --font C:\\Windows\\Fonts\\msyhbd.ttc。
  --width 另存一份等比缩放版（文件名加 _<宽>）。
"""
import argparse
from PIL import Image, ImageDraw, ImageFont, ImageFilter


def gold_text(base, text, font, xy):
    W, H = base.size
    mask = Image.new("L", base.size, 0)
    ImageDraw.Draw(mask).text(xy, text, font=font, fill=255, anchor="lm")
    shadow = Image.new("RGBA", base.size, (0, 0, 0, 0))
    shadow.putalpha(mask.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.9)))
    base.alpha_composite(shadow)
    bb = mask.getbbox()
    grad = Image.new("RGBA", base.size)
    gd = ImageDraw.Draw(grad)
    for y in range(bb[1], bb[3] + 1):
        t = (y - bb[1]) / max(1, bb[3] - bb[1])
        gd.line([(0, y), (W, y)], fill=(int(255 - 30 * t), int(240 - 110 * t), int(170 - 150 * t), 255))
    grad.putalpha(mask)
    outline = Image.new("RGBA", base.size, (60, 30, 0, 255))
    outline.putalpha(mask.filter(ImageFilter.MaxFilter(7)))
    base.alpha_composite(outline)
    base.alpha_composite(grad)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--line", action="append", required=True, help="文字:字号")
    ap.add_argument("--font", default=r"C:\Windows\Fonts\impact.ttf")
    ap.add_argument("--x", type=float, default=0.075)
    ap.add_argument("--y0", type=float, default=0.30)
    ap.add_argument("--dy", type=float, default=0.22)
    ap.add_argument("--width", type=int, default=0)
    a = ap.parse_args()
    im = Image.open(a.src).convert("RGBA")
    W, H = im.size
    for i, ln in enumerate(a.line):
        text, size = ln.rsplit(":", 1)
        gold_text(im, text, ImageFont.truetype(a.font, int(size)), (int(W * a.x), int(H * (a.y0 + i * a.dy))))
    im = im.convert("RGB")
    im.save(a.out, optimize=True)
    if a.width:
        stem = a.out.rsplit(".", 1)[0]
        im.resize((a.width, round(H * a.width / W)), Image.LANCZOS).save(f"{stem}_{a.width}.png", optimize=True)
    print("ok", a.out)


if __name__ == "__main__":
    main()
