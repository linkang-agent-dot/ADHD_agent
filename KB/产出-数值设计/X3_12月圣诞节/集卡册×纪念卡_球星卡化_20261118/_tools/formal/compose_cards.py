# -*- coding: utf-8 -*-
"""球星卡正式版卡面合成（12-01 用户「出正式版的」「看的人难受啊」）。
底图 = 现役纪念卡 face1 真卡面（只读）；上面只叠：①框的材质升级 ②光效 ③铭牌 / 徽章 / 签名。不抠人物、不分层。
- 普通：原样。
- 稀有：把 face1 自带金框程序化换成「抛光银」（只动框像素，位置零偏差）+ Refractor 亮带（只在一条斜带里）。
- 传说：AI 升级金框（frame_legend_gold_A）+ Prizm 棱镜光（按人物遮罩压淡，主要落在背景和框上）+ 编号首发合一铭牌（底部中间装饰位）。
- 特卡：AI 至尊框（frame_special_B）+ 只叠白金高光（不改肤色）+ 1 OF 1 铭牌（顶部中间装饰位）+ 来源徽章（底部中间装饰位）+ 烫金签名。
人物遮罩（_masks/*_person.png，rembg u2net_human_seg）只用来「压淡光效」，不参与卡面分层。
字体：Cinzel / Cinzel Decorative（雕刻衬线）+ Pinyon Script（签名），OFL，存 _tools/formal/fonts/。
用法：python -X utf8 compose_cards.py   → 效果图/正式版_20261201/正式卡面/*.png（680×1024）
"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
CASE = os.path.dirname(os.path.dirname(HERE))
FD = os.path.join(CASE, "效果图", "正式版_20261201")
KEYED = os.path.join(FD, "透明件")
MASKS = os.path.join(FD, "_masks")
OUT = os.path.join(FD, "正式卡面")
FONTS = os.path.join(HERE, "fonts")
FACE_DIR = r"C:\x3-project\client\Assets\Res\UI\Spirits\MemorialCardUpgrade"
FACES = {
    "samira": r"Samira\samira_t2_face1.png", "elina": r"Elina\elina_t2_face1.png",
    "tiamat": r"Tiamat\img_memorial_card_111_face1.png", "celeste": r"Celeste\celeste_t2_face1.png",
    "crystal": r"Crystal\crystal_t2_face1.png", "liuliu": r"Liuliu\liuliu_t2_face1.png",
    "marina": r"Marina\marina_t2_face1.png", "amina": r"Amina\img_memorial_card_101_face1.png",
    "elysia": r"Elysia\elysia_t2_face1.png", "frost": r"Frost\frost_t2_face1.png",
    "hopkins": r"Hopkins\hopkins_t2_face1.png", "cleopatra": r"Cleopatra\cleopatra_t2_face1.png",
}
S = 2                      # 2 倍工作分辨率，最后 LANCZOS 缩回 680×1024
W, H = 680 * S, 1024 * S
CHOSEN = {"frame_legend": "frame_legend_gold_A", "frame_special": "frame_special_A_alt1", "plate_serial": "plate_serial_A",
          "plate_1of1": "plate_1of1_A", "sig": "sig_flourish_A", "top3": "badge_top3_A", "top20": "badge_top20_A", "lucky": "badge_lucky_B"}


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def F_CINZEL(sz):
    f = font("Cinzel[wght].ttf", sz)
    try:
        f.set_variation_by_name("Bold")
    except Exception:
        pass
    return f


def PALA(sz):  # Palatino Linotype Bold：数字是标准衬线（Cinzel 的 1 像 I）
    return ImageFont.truetype(r"C:\Windows\Fonts\palab.ttf", sz)


def keyed(name):
    return Image.open(os.path.join(KEYED, name + ".png")).convert("RGBA")


def face(k):
    return Image.open(os.path.join(FACE_DIR, FACES[k])).convert("RGB").resize((W, H), Image.LANCZOS)


def person(k):
    p = os.path.join(MASKS, k + "_person.png")
    if not os.path.exists(p):
        # 本机 rembg 卡住时的兜底：画面中部椭圆当「人物区」（纪念卡人物基本居中），只用来压淡光效
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        e = ((x / W - 0.5) / 0.36) ** 2 + ((y / H - 0.52) / 0.42) ** 2
        return np.clip(1.25 - e, 0, 1)
    return np.asarray(Image.open(p).convert("L").resize((W, H), Image.BILINEAR)).astype(np.float32) / 255


# ---------------- 框：程序化银框（只动 face1 自带金框像素） ----------------
def frame_zone():
    z = Image.new("L", (W, H), 0); d = ImageDraw.Draw(z)
    b = int(0.040 * W); c = int(0.14 * W)
    d.rectangle((0, 0, W, b), 255); d.rectangle((0, H - b, W, H), 255); d.rectangle((0, 0, b, H), 255); d.rectangle((W - b, 0, W, H), 255)
    for x0, y0 in ((0, 0), (W - c, 0), (0, H - c), (W - c, H - c)):
        d.rectangle((x0, y0, x0 + c, y0 + c), 255)
    gw, gh = int(0.20 * W), int(0.085 * W)
    d.rectangle((W // 2 - gw // 2, 0, W // 2 + gw // 2, gh), 255); d.rectangle((W // 2 - gw // 2, H - gh, W // 2 + gw // 2, H), 255)
    d.rectangle((0, H // 2 - gw // 2, gh, H // 2 + gw // 2), 255); d.rectangle((W - gh, H // 2 - gw // 2, W, H // 2 + gw // 2), 255)
    return np.asarray(z.filter(ImageFilter.GaussianBlur(6))).astype(np.float32) / 255


def silverize(base):
    a = np.asarray(base).astype(np.float32) / 255
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx, mn = a.max(-1), a.min(-1)
    sat = (mx - mn) / (mx + 1e-6)
    hue = np.zeros_like(mx)
    m = (mx == r) & (mx > mn); hue[m] = ((g[m] - b[m]) / (mx[m] - mn[m])) * 60
    hue = (hue + 360) % 360
    gold = (hue > 12) & (hue < 58) & (sat > 0.28) & (mx > 0.22)
    gm = Image.fromarray((gold * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    gm = np.asarray(gm).astype(np.float32) / 255 * frame_zone()
    L = 0.30 * r + 0.59 * g + 0.11 * b
    L2 = np.clip((L - 0.45) * 1.35 + 0.58, 0, 1)
    silver = np.dstack([L2 * 0.93, L2 * 0.97, np.clip(L2 * 1.06 + 0.02, 0, 1)])
    out = a * (1 - gm[..., None]) + silver * gm[..., None]
    return Image.fromarray((out * 255).astype(np.uint8))


def overlay_frame(base, name):
    fr = keyed(CHOSEN[name]).resize((W, H), Image.LANCZOS)
    base = base.convert("RGBA")
    # 轻投影，让框压在卡面上
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(fr.getchannel("A").filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.55)))
    base.alpha_composite(sh, (0, 0)); base.alpha_composite(fr)
    return base.convert("RGB")


# ---------------- 光效 ----------------
def screen(base, light, alpha):
    a = np.asarray(base).astype(np.float32) / 255
    l = light.astype(np.float32)
    out = 1 - (1 - a) * (1 - l * alpha[..., None])
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))


def rainbow(t):
    return np.stack([0.5 + 0.5 * np.cos(2 * np.pi * (t + 0.00)), 0.5 + 0.5 * np.cos(2 * np.pi * (t + 0.33)), 0.5 + 0.5 * np.cos(2 * np.pi * (t + 0.67))], -1)


def fx_refractor(base, pm, mx=0.62):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    u = (x / W) + (y / H) * 0.42                 # 斜向坐标
    band = np.exp(-((u - (mx + 0.2)) / 0.085) ** 2)   # 只在一条亮带里
    lines = 0.5 + 0.5 * np.cos(2 * np.pi * (x * 0.9 - y * 0.38) / (11 * S))
    col = rainbow(u * 1.6 + 0.1) * (0.55 + 0.45 * lines[..., None])
    alpha = band * (0.42 - 0.22 * pm)
    return screen(base, col, alpha)


def fx_prizm(base, pm, lx=0.66, ly=0.30):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = x / W - lx, (y / H - ly) * (H / W)
    ang = (np.degrees(np.arctan2(dy, dx)) + 360) % 360
    r = np.sqrt(dx * dx + dy * dy)
    beams = np.clip(np.cos(np.radians(ang * 8)) * 1.6 - 0.6, 0, 1)
    tri = (np.abs(((x * 0.866 + y * 0.5) / (26 * S)) % 1 - 0.5) < 0.03) | (np.abs(((x * 0.866 - y * 0.5) / (26 * S)) % 1 - 0.5) < 0.03)
    col = rainbow(ang / 90.0)
    fall = np.clip(1.15 - r * 1.25, 0, 1)
    alpha = (beams * 0.36 + tri * 0.14) * fall * (1 - 0.88 * pm)   # 人物区压到很淡
    return screen(base, col, alpha)


def fx_superfractor(base, pm, lx=0.62, ly=0.34):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = x / W - lx, (y / H - ly) * (H / W)
    ang = np.degrees(np.arctan2(dy, dx)); r = np.sqrt(dx * dx + dy * dy)
    swirl = np.clip(np.cos(np.radians(ang * 18 + r * 900)) * 2 - 1.2, 0, 1)
    col = np.dstack([np.ones_like(x), np.full_like(x, 0.94), np.full_like(x, 0.80)])   # 白金高光，不染色
    glow = np.exp(-(r / 0.38) ** 2)
    alpha = (swirl * 0.16 + glow * 0.08) * (1 - 0.9 * pm)
    return screen(base, col, alpha)


# ---------------- 文字：烫金雕刻 ----------------
def gold_text(canvas, xy, text, f, anchor="mm", grad=((255, 244, 200), (226, 170, 72), (150, 92, 28)), stroke=2 * S, shadow=True):
    W0, H0 = canvas.size
    m = Image.new("L", (W0, H0), 0); ImageDraw.Draw(m).text(xy, text, font=f, fill=255, anchor=anchor)
    st = Image.new("L", (W0, H0), 0); ImageDraw.Draw(st).text(xy, text, font=f, fill=255, anchor=anchor, stroke_width=stroke)
    bb = st.getbbox()
    if not bb:
        return
    y0, y1 = bb[1], bb[3]
    gy = np.linspace(0, 1, H0)[:, None] * np.ones((1, W0))
    t = np.clip((gy * H0 - y0) / max(1, (y1 - y0)), 0, 1)
    c0, c1, c2 = [np.array(c, np.float32) for c in grad]
    fill = np.where(t[..., None] < 0.45, c0 + (c1 - c0) * (t[..., None] / 0.45), c1 + (c2 - c1) * ((t[..., None] - 0.45) / 0.55))
    fill_img = Image.fromarray(fill.clip(0, 255).astype(np.uint8), "RGB")
    if shadow:
        sh = Image.new("RGBA", (W0, H0), (0, 0, 0, 0)); sh.putalpha(st.filter(ImageFilter.GaussianBlur(2 * S)).point(lambda v: int(v * 0.85)))
        canvas.alpha_composite(sh, (0, S))
    dark = Image.new("RGBA", (W0, H0), (46, 24, 8, 0)); dark.putalpha(st); canvas.alpha_composite(dark)
    top = Image.new("RGBA", (W0, H0), (255, 250, 225, 0)); top.putalpha(ImageChops.subtract(m, m.transform(m.size, Image.AFFINE, (1, 0, 0, 0, 1, S))).point(lambda v: int(v * 0.8)))
    g = fill_img.convert("RGBA"); g.putalpha(m); canvas.alpha_composite(g); canvas.alpha_composite(top)


def place(canvas, img, cx, cy, width):
    h = int(img.height * width / img.width)
    im = img.resize((width, h), Image.LANCZOS)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(4 * S)).point(lambda v: int(v * 0.6)))
    canvas.alpha_composite(sh, (cx - width // 2, cy - h // 2 + 3 * S))
    canvas.alpha_composite(im, (cx - width // 2, cy - h // 2))
    return (cx - width // 2, cy - h // 2, cx + width // 2, cy + h // 2)


# ---------------- 各稀有度 ----------------
def card_common(k):
    return face(k)


def card_rare(k):
    return fx_refractor(silverize(face(k)), person(k))


def card_legend(k, serial="No. 0213"):
    pm = person(k)
    base = overlay_frame(fx_prizm(face(k), pm), "frame_legend").convert("RGBA")
    pw = int(0.50 * W)
    box = place(base, keyed(CHOSEN["plate_serial"]), W // 2, H - int(0.068 * W), pw)
    cy = box[1] + int((box[3] - box[1]) * 0.42)
    gold_text(base, (W // 2, cy), serial + "   \u00b7   2026  1ST", PALA(17 * S))
    return base.convert("RGB")


SP = {"top3": ("1 OF 1", "1"), "top20": ("07 / 20", "20"), "lucky": ("No. 0042", "\u2726")}


def card_special(k, variant, sig="Captain Lin"):
    pm = person(k)
    base = overlay_frame(fx_superfractor(face(k), pm), "frame_special").convert("RGBA")
    # 顶部中间：1 OF 1 / 名次 / 顺序号铭牌
    pw = int(0.50 * W)
    box = place(base, keyed(CHOSEN["plate_1of1"]), W // 2, int(0.066 * W), pw)
    cy = box[1] + int((box[3] - box[1]) * 0.62)
    gold_text(base, (W // 2, cy), SP[variant][0], PALA(18 * S))
    # 签名：烫金手写 + 细花线
    sy = H - int(0.31 * W)
    place(base, keyed(CHOSEN["sig"]), W // 2, sy + int(0.062 * W), int(0.70 * W))
    gold_text(base, (W // 2, sy), sig, font("PinyonScript-Regular.ttf", 46 * S), grad=((255, 246, 210), (238, 190, 96), (176, 112, 36)), stroke=2 * S)
    # 底部中间：来源徽章
    bw = int(0.235 * W)
    badge = keyed(CHOSEN[variant])
    box = place(base, badge, W // 2, H - int(0.105 * W), bw)
    # 徽章中心（按各徽章自身构图微调）
    off = {"top3": 0.60, "top20": 0.52, "lucky": 0.53}[variant]
    cy = box[1] + int((box[3] - box[1]) * off)
    if variant == "top3":
        gold_text(base, (W // 2, cy), "1", PALA(34 * S))
    elif variant == "top20":
        gold_text(base, (W // 2, cy - 7 * S), "TOP", F_CINZEL(10 * S), grad=((255, 255, 255), (214, 222, 234), (130, 140, 158)))
        gold_text(base, (W // 2, cy + 7 * S), "20", PALA(18 * S), grad=((255, 255, 255), (214, 222, 234), (130, 140, 158)))
    else:
        gold_text(base, (W // 2, cy), "\u2726", ImageFont.truetype(r"C:\Windows\Fonts\seguisym.ttf", 44 * S), grad=((240, 255, 248), (150, 240, 210), (60, 160, 130)))
    return base.convert("RGB")


def save(img, name):
    os.makedirs(OUT, exist_ok=True)
    img.resize((680, 1024), Image.LANCZOS).save(os.path.join(OUT, name + ".png"), optimize=True)
    print("OK", name)


def main():
    save(card_common("samira"), "1_普通_萨米拉")
    save(card_rare("elina"), "2_稀有_艾琳娜")
    save(card_legend("tiamat"), "3_传说_提亚马特")
    save(card_special("tiamat", "top3"), "4_特卡TOP3_提亚马特")
    save(card_special("tiamat", "top20"), "5_特卡TOP20_提亚马特")
    save(card_special("tiamat", "lucky"), "6_特卡抽奖_提亚马特")
    # 其余卡给 v7 / 效果图用
    for k in ("celeste",):
        save(card_legend(k, "No. 0087"), f"x_传说_{k}")
    for k in ("crystal", "liuliu", "marina"):
        save(card_rare(k), f"x_稀有_{k}")


if __name__ == "__main__":
    main()
