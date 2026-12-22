# -*- coding: utf-8 -*-
r"""女仆俱乐部互动补件：由一张透明全身图出「9 支视频共用首帧」+「点击遮罩」。

为什么：俱乐部视频第 0 帧 = 该皮肤游戏内全身形象原样（10-09 比对 100902/103301 确认），
直接合成比重新生图零漂移、零成本。站位按现役视频实测：人物上沿 ~70、下沿 ~1000（@1080 高），水平居中。
☠ 源图要用「游戏里实际显示的形象」：HeroSkin 配了 col20 展示视频时英雄界面播的是视频，
   不是 col6 立绘（琥珀 100901 就是立绘=合拢外套、视频=敞开外套，第一轮用错了）。

两步用法：
  1) 定框：python x3_heroclub_firstframe_mask.py <透明源.png> <输出目录> <RoleF英雄_皮肤> --grid
     → 出 _grid.png（1080×1440 带坐标网格），看图定头/手矩形
  2) 出件：python x3_heroclub_firstframe_mask.py <透明源.png> <输出目录> <RoleF英雄_皮肤> \
        --head x0,y0,x1,y1 --hand x0,y0,x1,y1 [--hand ...] [--base-frame 原皮视频首帧.png]
     → 首帧 透明/黑底/绿幕 1080×1440 + 黑底 810×1080 + <key>_mask.png(896×1200,P图 0黑/1红头/2绿身/3蓝手) + _预览图.png
坐标一律按 1080×1440 画布。
--no-reframe：源图已是 1080×1440 画布且站位不能动时用（补老皮肤缺的动作：首帧取现有 idle 第 0 帧，必须与现有 greet/idle 同位）。遮罩调色板取 x3-project 里 RoleF1009_0_mask.png。
"""
import argparse, os
import numpy as np
from PIL import Image, ImageDraw

PAL_SRC = r"C:\x3-project\client\Assets\Res\UI\Spirits\Club\images\mask\RoleF1009_0_mask.png"
W, H = 1080, 1440
TOP, BOT = round(70 * H / 1080), round(1000 * H / 1080)


def frame(src, keep=False):
    im = Image.open(src).convert("RGBA")
    if keep:
        return im.resize((W, H), Image.LANCZOS) if im.size != (W, H) else im
    a = np.array(im)[:, :, 3]
    ys, xs = np.where(a > 20)
    fig = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    s = (BOT - TOP) / fig.height
    fig = fig.resize((round(fig.width * s), round(fig.height * s)), Image.LANCZOS)
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    c.alpha_composite(fig, (round(W / 2 - fig.width / 2), TOP))
    return c


def on(c, col):
    b = Image.new("RGBA", c.size, col + (255,)); b.alpha_composite(c); return b.convert("RGB")


def box(s):
    return [int(v) for v in s.split(",")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("out"); ap.add_argument("key")
    ap.add_argument("--grid", action="store_true")
    ap.add_argument("--no-reframe", action="store_true")
    ap.add_argument("--head", type=box, action="append", default=[])
    ap.add_argument("--hand", type=box, action="append", default=[])
    ap.add_argument("--base-frame", help="原皮视频首帧(SBS 整帧)，预览图里并排对比站位")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    c = frame(a.src, a.no_reframe)
    if a.grid:
        g = on(c, (70, 50, 40)); d = ImageDraw.Draw(g)
        for v in range(0, max(W, H), 50):
            col = (255, 255, 0) if v % 100 == 0 else (200, 200, 200)
            d.line([(0, v), (W, v)], fill=col); d.line([(v, 0), (v, H)], fill=col)
            d.text((2, v), str(v), fill="yellow"); d.text((v + 2, 2), str(v), fill="yellow")
        g.save(os.path.join(a.out, "_grid.png")); print("grid ->", a.out); return
    sil = np.array(c)[:, :, 3] > 128
    lab = sil.astype(np.uint8)  # 1 身
    for v, boxes in ((2, a.head), (3, a.hand)):
        for x0, y0, x1, y1 in boxes:
            r = np.zeros_like(sil); r[y0:y1, x0:x1] = True; lab[r & sil] = v
    rgb = np.zeros((H, W, 3), np.uint8)
    for k, col in {1: (0, 255, 0), 2: (255, 0, 0), 3: (0, 0, 255)}.items(): rgb[lab == k] = col
    pal = Image.open(PAL_SRC)
    Image.fromarray(rgb).resize((896, 1200), Image.NEAREST).quantize(palette=pal, dither=Image.Dither.NONE) \
        .save(os.path.join(a.out, f"{a.key}_mask.png"))
    c.save(os.path.join(a.out, f"{a.key}_首帧_透明_1080x1440.png"))
    on(c, (0, 0, 0)).save(os.path.join(a.out, f"{a.key}_首帧_黑底_1080x1440.png"))
    on(c, (0, 177, 64)).save(os.path.join(a.out, f"{a.key}_首帧_绿幕_1080x1440.png"))
    blk = on(c, (0, 0, 0)).resize((810, 1080), Image.LANCZOS)
    blk.save(os.path.join(a.out, f"{a.key}_首帧_黑底_810x1080_视频原尺寸.png"))
    ov = blk.convert("RGBA"); mk = Image.fromarray(rgb).resize((810, 1080), Image.NEAREST).convert("RGBA")
    mk.putalpha(Image.fromarray(((lab > 0) * 110).astype(np.uint8)).resize((810, 1080))); ov.alpha_composite(mk)
    tiles = ([Image.open(a.base_frame).convert("RGB").crop((0, 0, 810, 1080))] if a.base_frame else []) + [blk, ov.convert("RGB")]
    pv = Image.new("RGB", (len(tiles) * 830 - 20, 1080), "white")
    for i, t in enumerate(tiles): pv.paste(t, (i * 830, 0))
    pv.save(os.path.join(a.out, "_预览图.png"))
    print("labels", dict(zip(*np.unique(lab, return_counts=True))), "->", a.out)


if __name__ == "__main__":
    main()
