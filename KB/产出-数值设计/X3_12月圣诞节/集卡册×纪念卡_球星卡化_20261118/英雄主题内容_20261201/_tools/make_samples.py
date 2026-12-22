# -*- coding: utf-8 -*-
"""拼示意卡面（只用现役立绘 / 卡面 / 已上线私密皮 / 圣诞皮定稿 2D），输出到 img/ 供 HTML 内嵌。不调用任何生成模型。"""
import os, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R = r"C:\x3-project\client\Assets\Res"
X = r"C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\英雄换装_圣诞皮肤规划_20261125"
FIN = X + r"\区分度改稿_20261126\gpt优化_sbs_20261126\_FINAL_圣诞双至尊资源整理"
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(os.path.dirname(HERE), "img"); os.makedirs(OUT, exist_ok=True)
FL = R + r"\UI\Spirits\Role\FullLength"
W, H = 340, 512
FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 22)
FONT_S = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 16)

def bg(top, bot, snow=True, seed=1):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=tuple(int(top[i] * (1 - t) + bot[i] * t) for i in range(3)))
    if snow:
        rnd = random.Random(seed)
        for _ in range(90):
            x, y, r = rnd.randint(0, W), rnd.randint(0, H), rnd.choice([1, 1, 2, 2, 3])
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))
    return im.filter(ImageFilter.GaussianBlur(0.6))

def figure(path, box_h=470, crop_top=0.0):
    im = Image.open(path).convert("RGBA")
    if crop_top: im = im.crop((0, int(im.height * crop_top), im.width, im.height))
    s = box_h / im.height; im = im.resize((int(im.width * s), box_h), Image.LANCZOS)
    if im.width > W * 1.25:
        c = (im.width - int(W * 1.25)) // 2; im = im.crop((c, 0, c + int(W * 1.25), box_h))
    return im

def frame(im, color, label, sub):
    d = ImageDraw.Draw(im)
    d.rectangle([3, 3, W - 4, H - 4], outline=color, width=6)
    d.rectangle([0, H - 64, W, H], fill=(10, 12, 20))
    d.text((14, H - 60), label, font=FONT, fill=color)
    d.text((14, H - 30), sub, font=FONT_S, fill=(220, 220, 220))
    d.rectangle([W - 74, 10, W - 10, 34], fill=(0, 0, 0)); d.text((W - 66, 11), "示意", font=FONT_S, fill=(255, 210, 90))
    return im

def compose(name, fig_path, top, bot, color, label, sub, seed=1, crop_top=0.0, box_h=470):
    im = bg(top, bot, seed=seed); f = figure(fig_path, box_h, crop_top)
    im.paste(f, ((W - f.width) // 2, H - 64 - f.height + 30), f)
    frame(im, color, label, sub).save(os.path.join(OUT, name), quality=82)

def card(name, src, color, label, sub, crop=None):
    im = Image.open(src).convert("RGB")
    if crop: im = im.crop(crop)
    s = max(W / im.width, H / im.height); im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    im = im.crop(((im.width - W) // 2, 0, (im.width - W) // 2 + W, H))
    frame(im, color, label, sub).save(os.path.join(OUT, name), quality=82)

GOLD, SILV, GRAY, PINK, RAIN = (255, 200, 80), (200, 220, 240), (170, 170, 170), (255, 120, 170), (160, 255, 220)
# 普通：原皮 + 圣诞场景（占位渐变+雪，正式由美术出场景）
compose("t1_normal_samira.jpg", FL + r"\Role_F_17.png", (20, 60, 40), (120, 20, 30), GRAY, "普通 · 赛米拉", "原皮立绘 + 圣诞场景", 1)
compose("t1_normal_elysia.jpg", FL + r"\Role_F_40.png", (25, 40, 80), (110, 25, 35), GRAY, "普通 · 爱莉希雅", "原皮立绘 + 圣诞场景", 2)
# 稀有：圣诞主题服装（复用今年圣诞传说皮 2D）
compose("t2_rare_samira.jpg", FIN + r"\01_赛米拉_圣夜狂猎女王\04_2D派生三件\Role_F_17_Skin06.png", (30, 50, 90), (180, 190, 220), SILV, "稀有 · 赛米拉", "圣诞服装（复用霜银 101706）", 3)
compose("t2_rare_elysia.jpg", FIN + r"\02_爱莉希雅_永冬女神\04_2D派生三件\Role_F_40_Skin06.png", (40, 70, 120), (200, 220, 240), SILV, "稀有 · 爱莉希雅", "圣诞服装（复用冬日公主 104006）", 4)
# 传说：同服装 + 加强场景 + 动态（用至尊 2D 示意加强版，正式=稀有同服装换场景）
compose("t3_legend_samira.jpg", FIN + r"\01_赛米拉_圣夜狂猎女王\04_2D派生三件\Role_F_17_Skin07.png", (60, 10, 20), (230, 170, 60), GOLD, "传说 · 赛米拉 ·动态", "同服装 + 加强场景 + 3 秒动态", 5)
card("t3_legend_ref_samira_t3.jpg", R + r"\UI\Spirits\MemorialCardUpgrade\Samira\samira_t3_face1.png", GOLD, "参考 · 现役纪念卡", "samira_t3 face1（带 3 秒动态）")
# 传说·私密向（只用已上线私密皮：万圣夜玫瑰 104204）
compose("t3_private_nightrose.jpg", FL + r"\Role_F_42_Skin04.png", (40, 5, 20), (120, 20, 50), PINK, "传说·私密向 · 夜玫瑰", "现役私密皮 104204（万圣已上线）", 6)
# TOP20：私密向动态（已上线私密皮：万圣阿迪娜 102205）
compose("top20_private_adina.jpg", FL + r"\Role_F_22_Skin05.png", (20, 10, 40), (90, 30, 90), RAIN, "TOP20 · 阿迪娜 ·动态", "现役私密皮 102205（万圣已上线）", 7)
# TOP3：至尊互动简化版小视频（现役万圣夜玫瑰至尊亲昵互动帧）
card("top3_video_nightrose.jpg", os.path.join(HERE, "img_src", "top3_nightrose_intimate_3s.png"), (255, 90, 90), "TOP3 · 夜玫瑰 ·小视频", "现役至尊 104203 亲昵互动帧", crop=(0, 0, 608, 1080))

# 矩阵头像：原皮立绘上半身
for hid in [17, 40, 30, 47, 44, 42, 22, 43, 14, 36, 34, 45, 9]:
    p = FL + rf"\Role_F_{hid}.png"
    if not os.path.exists(p): p = R + rf"\UI\Spirits\Role\FullLength_Install\Role_F_{hid}.png"
    im = Image.open(p).convert("RGBA"); bb = im.getbbox(); im = im.crop(bb)
    w = im.width; im = im.crop((int(w * .2), 0, int(w * .8), int(w * .6)))
    bgc = Image.new("RGBA", im.size, (32, 36, 48, 255)); bgc.alpha_composite(im)
    bgc.convert("RGB").resize((96, 96), Image.LANCZOS).save(os.path.join(OUT, f"head_{1000 + hid}.jpg"), quality=80)
print("ok", sorted(os.listdir(OUT)))
