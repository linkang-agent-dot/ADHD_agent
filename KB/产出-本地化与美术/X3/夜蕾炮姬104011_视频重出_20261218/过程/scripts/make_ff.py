# -*- coding: utf-8 -*-
"""把定稿立绘合到纯品红 #FF00FF 首帧：入场 9:16 1080x1920（人物高 86%、脚底 94%），俱乐部 3:4 1080x1440（对齐 104010 idle 首帧 top 53/1080、bottom 1007/1080）。"""
import sys
from PIL import Image
SRC = r"C:/ADHD_agent/KB/产出-本地化与美术/X3/夜蕾炮姬104011_立绘重出_20261218/104011_立绘_A_clean.png"
OUT = sys.argv[1]
im = Image.open(SRC).convert("RGBA")
bx = im.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox()
cut = im.crop(bx); w, h = cut.size
def make(W, H, top, bot, cx, name):
    s = (bot - top) / h
    c = cut.resize((round(w * s), round(h * s)), Image.LANCZOS)
    bg = Image.new("RGBA", (W, H), (255, 0, 255, 255))
    x = round(cx - c.size[0] / 2); y = round(top)
    bg.alpha_composite(c, (x, y))
    bg.convert("RGB").save(f"{OUT}/{name}")
    print(name, "scale", round(s, 4), "box", (x, y, x + c.size[0], y + c.size[1]))
make(1080, 1920, 1805 - 0.86 * 1920, 1805, 540, "ff_entrance_magenta_1080x1920.png")
k = 1440 / 1080
make(1080, 1440, 53 * k, 1007 * k, 405 * k, "ff_club_magenta_1080x1440.png")
