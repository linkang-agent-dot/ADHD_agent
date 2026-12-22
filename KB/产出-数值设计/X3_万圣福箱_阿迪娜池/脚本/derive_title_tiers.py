# 万圣至尊头衔三档派生（程序占位，建议美术精修）
# 输入：每人 1 张 752x192 头衔条 + 1 张 2048 头像框
# 输出（out_dir）：
#   img_Activity_hw_title_<hero>_{radiant,gold,silver}.png      752x192（radiant=原图；gold/silver=亮度→金/银渐变映射，保 alpha）
#   icon_global_halloweentitle_<hero>_{radiant,gold,silver}.png 256x256（取头衔中央装饰方块放大，同样三档着色）
#   Img_Player_AvatarFrame_hw_<hero>_supreme.png                256x256（头像框 LANCZOS 缩放）
# 用法：python derive_title_tiers.py <hero> <title.png> <frame.png> <out_dir>
import sys, os
from PIL import Image, ImageOps

GOLD = [(40, 22, 6), (150, 98, 30), (232, 186, 82), (255, 240, 190)]
SILVER = [(28, 30, 36), (120, 126, 138), (205, 210, 220), (250, 252, 255)]


def ramp(stops):
    lut = []
    n = len(stops) - 1
    for v in range(256):
        t = v / 255 * n
        i = min(int(t), n - 1)
        f = t - i
        a, b = stops[i], stops[i + 1]
        lut.append(tuple(round(a[k] + (b[k] - a[k]) * f) for k in range(3)))
    return lut


def tint(im, stops):
    im = im.convert("RGBA")
    a = im.getchannel("A")
    g = ImageOps.autocontrast(im.convert("L"), cutoff=1)
    lut = ramp(stops)
    rgb = Image.merge("RGB", [g.point([c[k] for c in lut]) for k in range(3)])
    out = rgb.convert("RGBA")
    out.putalpha(a)
    return out


TILE = {"radiant": ((70, 18, 40), (150, 40, 70)), "gold": ((70, 45, 12), (150, 105, 35)), "silver": ((50, 56, 68), (125, 135, 150))}


def tile(tier):
    from PIL import ImageDraw
    a, b = TILE[tier]
    bg = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    grad = Image.new("RGBA", (256, 256))
    for y in range(256):
        f = y / 255
        c = tuple(round(b[k] + (a[k] - b[k]) * f) for k in range(3)) + (255,)
        ImageDraw.Draw(grad).line([(0, y), (255, y)], fill=c)
    mask = Image.new("L", (256, 256), 0)
    ImageDraw.Draw(mask).rounded_rectangle([18, 30, 238, 226], radius=28, fill=255)
    bg.paste(grad, (0, 0), mask)
    ImageDraw.Draw(bg).rounded_rectangle([18, 30, 238, 226], radius=28, outline=(255, 235, 190, 200) if tier != "silver" else (235, 240, 250, 200), width=4)
    return bg


def icon_from_title(im, tier):
    w, h = im.size
    s = h  # 中央 h×h 方块
    crop = im.crop(((w - s) // 2, 0, (w + s) // 2, h)).resize((236, 236), Image.LANCZOS)
    out = tile(tier)
    out.alpha_composite(crop, (10, 10))
    return out


def main(hero, title, frame, out):
    os.makedirs(out, exist_ok=True)
    t = Image.open(title).convert("RGBA")
    assert t.size == (752, 192), t.size
    tiers = {"radiant": t, "gold": tint(t, GOLD), "silver": tint(t, SILVER)}
    for k, im in tiers.items():
        im.save(os.path.join(out, f"img_Activity_hw_title_{hero}_{k}.png"))
        icon_from_title(im, k).save(os.path.join(out, f"icon_global_halloweentitle_{hero}_{k}.png"))
    Image.open(frame).convert("RGBA").resize((256, 256), Image.LANCZOS).save(
        os.path.join(out, f"Img_Player_AvatarFrame_hw_{hero}_supreme.png"))
    print("ok", hero, out)


if __name__ == "__main__":
    main(*sys.argv[1:5])
