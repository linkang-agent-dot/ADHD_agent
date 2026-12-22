# -*- coding: utf-8 -*-
"""一期美术卡面合成：无框满版原画 -> 680x1024 套框卡面。
- 普通：原金框（从现役 samira_t2_face1 移植框像素，同 frame_transplant.py 的蒙版法，做成透明框件缓存 _frame_common_gold.png）
- 稀有：正式版透明件 frame_rare_silver_A（只保留四边框带 + 四角饰件，去掉内侧残留底图）
- 传说：正式版透明件 frame_legend_gold_A + plate_serial_A 编号铭牌
用法：
  python -X utf8 compose.py card <tier> <原画> <输出png> [--serial "No. 0001"] [--yoff 0]
  python -X utf8 compose.py frames            # 只重建框件缓存
  python -X utf8 compose.py overlay <tier> <输出png> [--serial ...]   # 导出该档「框+铭牌」透明叠层（视频逐帧叠用）
"""
import os, sys, argparse
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont, ImageChops
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
CASE = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))          # 集卡册×纪念卡_球星卡化_20261118
KEYED = os.path.join(CASE, "效果图", "正式版_20261201", "透明件")
FONTS = os.path.join(CASE, "_tools", "formal", "fonts")
FACE1 = r"C:\x3-project\client\Assets\Res\UI\Spirits\MemorialCardUpgrade\Samira\samira_t2_face1.png"   # 只读
CACHE = os.path.join(HERE, "frames")
W, H = 1360, 2048          # 2 倍工作分辨率


def common_gold_frame():
    p = os.path.join(CACHE, "_frame_common_gold.png")
    if os.path.exists(p):
        return Image.open(p).convert("RGBA")
    f1 = Image.open(FACE1).convert("RGB").resize((W, H), Image.LANCZOS)
    F = np.asarray(f1).astype(int)
    R, G, B = F[..., 0], F[..., 1], F[..., 2]
    gold = (R > 110) & (R - B > 45) & (G > 60) & (R >= G) & (G - B > 15)
    box = np.zeros((H, W), bool); c = 230
    box[:c, :c] = box[:c, W - c:] = box[H - c:, :c] = box[H - c:, W - c:] = True
    box[:170, W // 2 - 150: W // 2 + 150] = True
    box[H - 260:, W // 2 - 190: W // 2 + 190] = True
    band = np.zeros((H, W), bool); b = 34
    band[:b, :] = band[-b:, :] = band[:, :b] = band[:, -b:] = True
    g = ndimage.binary_closing(gold & box, iterations=2)
    g = ndimage.binary_fill_holes(g)
    g = ndimage.binary_opening(g, iterations=1)
    mx = F.max(axis=2); mn = F.min(axis=2)
    gemlike = (((mx - mn) < 40) | ((B > R) & (B > G))) & box
    near = ndimage.binary_dilation(g, iterations=45)
    gem = ndimage.binary_opening(gemlike & near, iterations=2)
    lab, n = ndimage.label(gem); keep = np.zeros_like(gem)
    for i in range(1, n + 1):
        comp = lab == i; ys, xs = np.where(comp)
        h_, w_ = np.ptp(ys) + 1, np.ptp(xs) + 1
        if 400 < comp.sum() < 40000 and 0.6 < h_ / w_ < 1.6 and comp.sum() / (h_ * w_) > 0.5:
            keep |= comp
    g = ndimage.binary_fill_holes(g | ndimage.binary_dilation(keep, iterations=3))
    m = Image.fromarray(((g | band) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.2))
    fr = f1.convert("RGBA"); fr.putalpha(m)
    os.makedirs(CACHE, exist_ok=True); fr.save(p)
    return fr


def rare_silver_frame():
    p = os.path.join(CACHE, "_frame_rare_silver.png")
    if os.path.exists(p):
        return Image.open(p).convert("RGBA")
    fr = Image.open(os.path.join(KEYED, "frame_rare_silver_A.png")).convert("RGBA").resize((W, H), Image.LANCZOS)
    a = np.asarray(fr)[..., 3].astype(np.float32)
    # 只保留：四边框带（宽 4.2%）+ 四角饰件圆区 + 边中点饰件；内侧残留的底图块全部去掉
    keep = Image.new("L", (W, H), 0); d = ImageDraw.Draw(keep)
    bw = int(0.042 * W)
    d.rectangle((0, 0, W, bw), 255); d.rectangle((0, H - bw, W, H), 255)
    d.rectangle((0, 0, bw, H), 255); d.rectangle((W - bw, 0, W, H), 255)
    r = int(0.075 * W)
    for cx, cy in ((0, 0), (W, 0), (0, H), (W, H)):
        d.ellipse((cx - r, cy - r, cx + r, cy + r), 255)
    g = int(0.05 * W)
    for cx, cy in ((W // 2, 0), (W // 2, H), (0, H // 2), (W, H // 2)):
        d.ellipse((cx - g, cy - g, cx + g, cy + g), 255)
    k = np.asarray(keep.filter(ImageFilter.GaussianBlur(2))).astype(np.float32) / 255
    # 透明件抠得不干净（饰件缝里留着青色底图）⇒ 只保留「银色像素」：高亮、低饱和；宝石=高亮即可；再外扩 2px 带上描边暗线
    rgb = np.asarray(fr)[..., :3].astype(np.float32)
    lum = rgb.mean(-1); sat = rgb.max(-1) - rgb.min(-1)
    silver = ((lum > 95) & (sat < 45)) | ((lum > 150) & (sat < 60))
    # 饰件圆区以外的直边框条：银条是中性灰，淡青残留块一律去掉（sat>=28 且偏蓝）
    orn = Image.new("L", (W, H), 0); d2 = ImageDraw.Draw(orn)
    for cx, cy in ((0, 0), (W, 0), (0, H), (W, H)):
        d2.ellipse((cx - r, cy - r, cx + r, cy + r), 255)
    for cx, cy in ((W // 2, 0), (W // 2, H), (0, H // 2), (W, H // 2)):
        d2.ellipse((cx - g, cy - g, cx + g, cy + g), 255)
    orn = np.asarray(orn) > 0
    cyan = (sat >= 28) & (rgb[..., 2] > rgb[..., 0] + 15)
    silver &= ~(cyan & ~orn)
    silver = ndimage.binary_closing(silver, iterations=2)
    silver = ndimage.binary_opening(silver, iterations=1)
    silver = ndimage.binary_dilation(silver, iterations=2)
    sm = np.asarray(Image.fromarray((silver * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.0))).astype(np.float32) / 255
    a2 = a * k * sm
    out = fr.copy(); out.putalpha(Image.fromarray(a2.clip(0, 255).astype("uint8")))
    os.makedirs(CACHE, exist_ok=True); out.save(p)
    return out


def legend_gold_frame():
    return Image.open(os.path.join(KEYED, "frame_legend_gold_A.png")).convert("RGBA").resize((W, H), Image.LANCZOS)


def PALA(sz):
    return ImageFont.truetype(r"C:\Windows\Fonts\palab.ttf", sz)


def gold_text(canvas, xy, text, f):
    W0, H0 = canvas.size
    m = Image.new("L", (W0, H0), 0); ImageDraw.Draw(m).text(xy, text, font=f, fill=255, anchor="mm")
    st = Image.new("L", (W0, H0), 0); ImageDraw.Draw(st).text(xy, text, font=f, fill=255, anchor="mm", stroke_width=4)
    bb = st.getbbox()
    y0, y1 = bb[1], bb[3]
    t = np.clip((np.arange(H0)[:, None] - y0) / max(1, y1 - y0), 0, 1) * np.ones((1, W0))
    c0, c1, c2 = np.array((255, 244, 200.)), np.array((226, 170, 72.)), np.array((150, 92, 28.))
    tt = t[..., None]
    fill = np.where(tt < 0.45, c0 + (c1 - c0) * (tt / 0.45), c1 + (c2 - c1) * ((tt - 0.45) / 0.55))
    sh = Image.new("RGBA", (W0, H0), (0, 0, 0, 0)); sh.putalpha(st.filter(ImageFilter.GaussianBlur(4)).point(lambda v: int(v * 0.85)))
    canvas.alpha_composite(sh, (0, 2))
    dark = Image.new("RGBA", (W0, H0), (46, 24, 8, 0)); dark.putalpha(st); canvas.alpha_composite(dark)
    g = Image.fromarray(fill.clip(0, 255).astype(np.uint8), "RGB").convert("RGBA"); g.putalpha(m); canvas.alpha_composite(g)


def place(canvas, img, cx, cy, width):
    h = int(img.height * width / img.width)
    im = img.resize((width, h), Image.LANCZOS)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.6)))
    canvas.alpha_composite(sh, (cx - width // 2, cy - h // 2 + 6))
    canvas.alpha_composite(im, (cx - width // 2, cy - h // 2))
    return (cx - width // 2, cy - h // 2, cx + width // 2, cy + h // 2)


def overlay(tier, serial="No. 0001"):
    """该档的「框 + 铭牌」透明叠层，W×H。"""
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if tier == "common":
        ov.alpha_composite(common_gold_frame())
    elif tier == "rare":
        fr = rare_silver_frame()
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(fr.getchannel("A").filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.5)))
        ov.alpha_composite(sh); ov.alpha_composite(fr)
    else:
        fr = legend_gold_frame()
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(fr.getchannel("A").filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.55)))
        ov.alpha_composite(sh); ov.alpha_composite(fr)
        plate = Image.open(os.path.join(KEYED, "plate_serial_A.png")).convert("RGBA")
        box = place(ov, plate, W // 2, H - int(0.068 * W), int(0.50 * W))
        cy = box[1] + int((box[3] - box[1]) * 0.42)
        gold_text(ov, (W // 2, cy), serial + "   \u00b7   2026  XMAS", PALA(34))
    return ov


def fit_art(path, yoff=0.0):
    src = Image.open(path).convert("RGB")
    s = max(W / src.width, H / src.height)
    nw, nh = round(src.width * s), round(src.height * s)
    src = src.resize((nw, nh), Image.LANCZOS)
    x0 = (nw - W) // 2; y0 = int((nh - H) / 2 * (1 + yoff))
    return src.crop((x0, y0, x0 + W, y0 + H)).convert("RGBA")


def card(tier, art, out, serial="No. 0001", yoff=0.0):
    base = fit_art(art, yoff)
    base.alpha_composite(overlay(tier, serial))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    base.convert("RGB").resize((680, 1024), Image.LANCZOS).save(out, optimize=True)
    print("OK", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd"); ap.add_argument("args", nargs="*")
    ap.add_argument("--serial", default="No. 0001"); ap.add_argument("--yoff", type=float, default=0.0)
    a = ap.parse_args()
    if a.cmd == "frames":
        for f in ("_frame_common_gold.png", "_frame_rare_silver.png"):
            p = os.path.join(CACHE, f)
            if os.path.exists(p):
                os.remove(p)
        common_gold_frame(); rare_silver_frame(); print("frames rebuilt")
    elif a.cmd == "card":
        card(a.args[0], a.args[1], a.args[2], a.serial, a.yoff)
    elif a.cmd == "overlay":
        overlay(a.args[0], a.serial).resize((680, 1024), Image.LANCZOS).save(a.args[1]); print("OK", a.args[1])
