# -*- coding: utf-8 -*-
"""W4 海盗巡航：自查 6 张规格 + 生成两张预览图。"""
import os, sys
from PIL import Image

OUT = r"C:\ADHD_agent\KB\产出-数值设计\X3_周年庆\美术_W4海盗巡航"
SLOTS = ["start", "diamond", "lucky", "treasure", "mystery"]
BG = os.path.join(OUT, "img_Activity_voyage_anniversary_bg_pirate.png")
ISL = [os.path.join(OUT, "img_Activity_voyage_anniversary_island_pirate_%s.png" % s) for s in SLOTS]

def selfcheck():
    ok = True
    print("=== 规格自查 ===")
    for p, want_mode, want_size in [(BG, "RGB", (540, 960))] + [(f, "RGBA", (184, 224)) for f in ISL]:
        if not os.path.exists(p):
            print("MISSING  %s" % os.path.basename(p)); ok = False; continue
        im = Image.open(p)
        alpha = im.split()[-1].getextrema() if im.mode == "RGBA" else None
        flag = "OK "
        if im.size != want_size or im.mode != want_mode:
            flag = "BAD"; ok = False
        if want_mode == "RGBA" and (alpha is None or alpha[0] != 0 or alpha[1] != 255):
            flag = "BAD"; ok = False
        print("%s %-58s size=%s mode=%s alpha=%s" % (flag, os.path.basename(p), im.size, im.mode, alpha))
    return ok

def contact_sheet():
    W, H, GAP, PAD = 184, 224, 16, 16
    sheet = Image.new("RGB", (PAD * 2 + W * 5 + GAP * 4, PAD * 2 + H), (58, 58, 62))
    for i, f in enumerate(ISL):
        im = Image.open(f).convert("RGBA")
        sheet.paste(im, (PAD + i * (W + GAP), PAD), im)
    p = os.path.join(OUT, "_岛屿件拼图预览.png")
    sheet.save(p); print("saved", p, sheet.size)

def overlay():
    bg = Image.open(BG).convert("RGBA")
    # 椭圆区大致范围（参照 frost/samira：椭圆约占 x 0.10~0.90, y 0.27~0.95）
    spots = [(0.50, 0.36), (0.24, 0.52), (0.76, 0.52), (0.34, 0.72), (0.66, 0.72)]
    for f, (cx, cy) in zip(ISL, spots):
        im = Image.open(f).convert("RGBA")
        x = int(bg.width * cx - im.width / 2)
        y = int(bg.height * cy - im.height / 2)
        bg.alpha_composite(im, (max(0, x), max(0, y)))
    p = os.path.join(OUT, "_背景叠岛屿预览.png")
    bg.convert("RGB").save(p); print("saved", p, bg.size)

if __name__ == "__main__":
    good = selfcheck()
    if os.path.exists(BG) and all(os.path.exists(f) for f in ISL):
        contact_sheet(); overlay()
    else:
        print("!! 文件不全，跳过预览合成")
    sys.exit(0 if good else 1)
