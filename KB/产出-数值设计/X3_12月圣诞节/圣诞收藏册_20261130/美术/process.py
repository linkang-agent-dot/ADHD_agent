# -*- coding: utf-8 -*-
"""圣诞收藏册美术后处理：品红幕拼板 → 拆格 → 抠品红 → 去品红溢色 → 按黑五同类件内容框缩放居中 → 落 out/。
抠法（确定性）：m = min(R,B) - G 为品红度。
  - 与格子外缘连通的强品红（m>70）= 背景；enclosed=True 时，物件内部封闭的强品红（m>110，如杯柄圈内）也抠掉（拼板禁用品红/粉色，物件本身没有这么品红的像素）。
  - 背景外扩 3px 环带按 m 给软 alpha；环带及半透明像素去溢色：R,B 各减去 max(0, min(R,B)-G)。
用法: python process.py   （按 JOBS 处理已下载的 _raw/*.png；选哪张候选在 PICK 里改）
"""
import numpy as np
from pathlib import Path
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).parent; RAW = HERE / "_raw"; OUT = HERE / "out"; OUT.mkdir(exist_ok=True)

def key(rgb, enclosed=True):
    a = rgb.astype(np.float32); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = np.minimum(r, b) - g
    strong = m > 70
    lab, _ = ndimage.label(strong)
    border = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    bg = np.isin(lab, border[border > 0])
    if enclosed:
        bg |= (m > 110)
    near = ndimage.binary_dilation(bg, iterations=3) & ~bg
    alpha = np.ones(m.shape, np.float32); alpha[bg] = 0
    soft = np.clip(1 - (m - 15) / 55.0, 0, 1)
    alpha[near] = np.minimum(alpha[near], soft[near])
    band = ndimage.binary_dilation(bg, iterations=6) & ~bg
    spill = np.clip(m, 0, None)
    fix = band | (alpha < 0.99)
    r2 = np.where(fix, r - spill, r); b2 = np.where(fix, b - spill, b)
    return np.dstack([r2, g, b2, alpha * 255]).clip(0, 255).astype(np.uint8)

GLOW = {(5, 7): "gold", (5, 8): "gold", (5, 9): "red", (6, 4): "gold", (6, 5): "gold", (6, 6): "gold", (6, 7): "gold", (6, 8): "red", (6, 9): "red"}
DESPILL_ALL = {(3, 4)}  # 牛奶杯玻璃边
GLOW_RGB = {"gold": (255, 196, 72), "red": (235, 40, 52)}

def key_hard(rgb):
    """光晕件：AI 在品红上画的光晕必然混成粉色，整体按品红度去掉（含光晕），只留实体，再程序补品质光晕。"""
    a = rgb.astype(np.float32); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = np.minimum(r, b) - g
    alpha = np.clip(1 - (m - 8) / 40.0, 0, 1)
    lab, n = ndimage.label(alpha > 0.5)
    if n > 1:  # 去掉漂浮的光点碎片，只留主体
        big = np.argmax(ndimage.sum(np.ones_like(alpha), lab, range(1, n + 1))) + 1
        keep = ndimage.binary_dilation(lab == big, iterations=4)
        alpha = np.where(keep, alpha, 0)
    spill = np.clip(m, 0, None)
    return np.dstack([r - spill, g, b - spill, alpha * 255]).clip(0, 255).astype(np.uint8)

def add_glow(im, kind, size=256, box=222):
    """仿黑五 5★金 / 6★红 外发光：先把实体缩进留出光晕的框，再在其下垫一层模糊外扩光。"""
    from PIL import ImageFilter
    body = place(im, (size, size), (box - 26, box - 26))
    a = body.getchannel("A")
    glow_a = a.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(7))
    glow_a = glow_a.point(lambda v: min(255, int(v * 1.25)))
    glow = Image.new("RGBA", (size, size), GLOW_RGB[kind] + (0,)); glow.putalpha(glow_a)
    rim_a = a.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.5))
    rim = Image.new("RGBA", (size, size), tuple(min(255, c + 30) for c in GLOW_RGB[kind]) + (0,)); rim.putalpha(rim_a.point(lambda v: int(v * 0.9)))
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0)); out.alpha_composite(glow); out.alpha_composite(rim); out.alpha_composite(body)
    return out

def bbox(im, thr=16):
    return im.getchannel("A").point(lambda v: 255 if v > thr else 0).getbbox()

def place(im, size, box, center=None):
    """把内容缩放到不超过 box(w,h)，贴到 size 画布中心（或 center 指定的中心）。"""
    im = im.crop(bbox(im))
    s = min(box[0] / im.width, box[1] / im.height)
    im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    c = Image.new("RGBA", size, (0, 0, 0, 0))
    cx, cy = center or (size[0] / 2, size[1] / 2)
    c.paste(im, (round(cx - im.width / 2), round(cy - im.height / 2)), im)
    return c

def cells(src, cols, rows, enclosed=True, hard=()):
    rgb = np.asarray(Image.open(src).convert("RGB")); H, W = rgb.shape[:2]
    out = []
    for j in range(rows):
        for i in range(cols):
            c = rgb[j * H // rows:(j + 1) * H // rows, i * W // cols:(i + 1) * W // cols]
            k = Image.fromarray(key_hard(c) if (j * cols + i) in hard else key(c, enclosed), "RGBA")
            # 只保留最大连通物件 + 与其相距不远的碎片（光晕星点），去掉邻格侵入的边角
            a = np.asarray(k)[..., 3] > 16
            lab, n = ndimage.label(ndimage.binary_dilation(a, iterations=12))
            if n > 1:
                big = np.argmax(ndimage.sum(a, lab, range(1, n + 1))) + 1
                arr = np.asarray(k).copy(); arr[..., 3][lab != big] = 0; k = Image.fromarray(arr, "RGBA")
            out.append(k)
    return out

# 黑五同类件内容框（实测 _refs_bf 外接框）
CARD = ((256, 256), (222, 222))
NAMES_COVER = ["feast", "workshop", "fireside", "market", "winter", "hunt"]
PICK = {"cover": "xmas_cover_alt1.png"}  # 其余默认主图（11-30 自查选定）

def run():
    done = []
    for g in range(1, 7):
        f = RAW / PICK.get(f"b{g}", f"xmas_b{g}.png")
        if not f.exists(): continue
        hard = [i for i in range(9) if (g, i + 1) in GLOW]
        for i, im in enumerate(cells(f, 3, 3, hard=hard)):
            n = f"img_card_v2_xmas_c{g}_{i + 1}.png"
            res = add_glow(im, GLOW[(g, i + 1)]) if (g, i + 1) in GLOW else place(im, *CARD)
            if (g, i + 1) in DESPILL_ALL:  # 玻璃件透出品红：整张去品红溢色（该件无合法紫/粉内容）
                a = np.asarray(res).astype(np.int16); sp = np.clip(np.minimum(a[..., 0], a[..., 2]) - a[..., 1], 0, None)
                a[..., 0] -= sp; a[..., 2] -= sp; res = Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")
            res.save(OUT / n); done.append(n)
    f = RAW / PICK.get("covers", "xmas_covers.png")
    if f.exists():
        for i, im in enumerate(cells(f, 3, 2)):
            n = f"img_card_v2_theme_xmas_{NAMES_COVER[i]}.png"; place(im, (256, 256), (240, 240)).save(OUT / n); done.append(n)
    f = RAW / PICK.get("packs", "xmas_packs.png")
    if f.exists():
        cs = cells(f, 3, 2, enclosed=False)
        for i in range(4):
            n = f"img_card_v2_pack_xmas_t{i + 1}.png"; place(cs[i], (256, 256), (172, 213)).save(OUT / n); done.append(n)
        n = "img_card_v2_xmas_star_coin.png"; place(cs[4], (256, 256), (192, 192)).save(OUT / n); done.append(n)
    f = RAW / PICK.get("emblem", "xmas_emblem.png")
    if f.exists():
        im = cells(f, 1, 1)[0]; n = "img_card_v2_xmas_emblem.png"; place(im, (512, 512), (480, 480)).save(OUT / n); done.append(n)
    for key_, n, size, box in [("header", "img_card_v2_xmas_header.png", (1041, 282), (756, 258)),
                               ("cover", "img_card_v2_xmas_cover.png", (376, 480), (340, 416)),
                               ("title_icon", "icon_global_festivaltitle_xmas.png", (256, 256), (252, 200))]:
        f = RAW / PICK.get(key_, f"xmas_{key_}.png")
        if f.exists():
            im = cells(f, 1, 1, enclosed=False)[0]; place(im, size, box).save(OUT / n); done.append(n)
    for key_, n in [("np_self", "np_src_self.png"), ("np_map", "np_src_map.png")]:
        f = RAW / PICK.get(key_, f"xmas_{key_}.png")
        if f.exists():
            im = cells(f, 1, 1, enclosed=True)[0]; im.crop(bbox(im)).save(OUT / n); done.append(n)
    return done

if __name__ == "__main__":
    print("\n".join(run()))
