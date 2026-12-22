# -*- coding: utf-8 -*-
"""改前 / 改后同位置对比 + 贴卡元素局部放大与卡框角花并排（自检用）。
输出：效果图/正式版_20261201/对比/改前改后_*.png、局部_*.png
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(os.path.dirname(os.path.dirname(HERE)), "效果图", "正式版_20261201")
BEF, AFT, OUT = os.path.join(FD, "改前"), os.path.join(FD, "正式卡面"), os.path.join(FD, "对比")
FNT = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 26)
PAIRS = [("1_普通.png", "1_普通_萨米拉.png", "普通"), ("2_稀有.png", "2_稀有_艾琳娜.png", "稀有"), ("3_传说.png", "3_传说_提亚马特.png", "传说"),
         ("5_特卡TOP3.png", "4_特卡TOP3_提亚马特.png", "特卡 TOP3"), ("6_特卡TOP20.png", "5_特卡TOP20_提亚马特.png", "特卡 TOP20"), ("7_特卡抽奖.png", "6_特卡抽奖_提亚马特.png", "特卡 抽奖")]


def fit(im, w, h):
    im = im.convert("RGB"); r = min(w / im.width, h / im.height)
    return im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)


def main():
    os.makedirs(OUT, exist_ok=True)
    # 1) 总览：上排改前、下排改后
    cw, ch = 340, 512
    sheet = Image.new("RGB", (len(PAIRS) * (cw + 16) + 120, 2 * (ch + 50) + 20), (24, 20, 18)); d = ImageDraw.Draw(sheet)
    d.text((10, 40 + ch // 2), "改前", fill=(240, 200, 120), font=FNT); d.text((10, 90 + ch + ch // 2), "改后", fill=(140, 230, 150), font=FNT)
    for i, (b, a, n) in enumerate(PAIRS):
        x = 110 + i * (cw + 16)
        d.text((x, 6), n, fill=(240, 230, 210), font=FNT)
        sheet.paste(fit(Image.open(os.path.join(BEF, b)), cw, ch), (x, 44))
        sheet.paste(fit(Image.open(os.path.join(AFT, a)), cw, ch), (x, 94 + ch))
    sheet.save(os.path.join(OUT, "改前改后_总览.png"), optimize=True)
    # 2) 每张：改前 | 改后 原尺寸并排
    for b, a, n in PAIRS:
        A = Image.open(os.path.join(AFT, a)).convert("RGB")
        B = fit(Image.open(os.path.join(BEF, b)), A.width, A.height)
        s = Image.new("RGB", (A.width * 2 + 30, A.height + 50), (24, 20, 18)); dd = ImageDraw.Draw(s)
        dd.text((10, 8), f"{n}｜改前", fill=(240, 200, 120), font=FNT); dd.text((A.width + 40, 8), f"{n}｜改后（680×1024 原尺寸）", fill=(140, 230, 150), font=FNT)
        s.paste(B, ((A.width - B.width) // 2, 46)); s.paste(A, (A.width + 30, 46))
        s.save(os.path.join(OUT, f"改前改后_{n.replace(' ', '')}.png"), optimize=True)
    # 3) 局部放大：贴卡元素 vs 同卡角花（同倍率 2x）
    crops = [("3_传说_提亚马特.png", (210, 940, 470, 1024), (0, 0, 130, 130), "传说｜编号首发铭牌 vs 角花"),
             ("4_特卡TOP3_提亚马特.png", (190, 0, 490, 80), (0, 0, 130, 130), "特卡｜1 OF 1 铭牌 vs 角花"),
             ("4_特卡TOP3_提亚马特.png", (250, 880, 430, 1024), (550, 894, 680, 1024), "特卡｜TOP3 徽章 vs 角花"),
             ("5_特卡TOP20_提亚马特.png", (250, 880, 430, 1024), (550, 894, 680, 1024), "特卡｜TOP20 徽章 vs 角花"),
             ("6_特卡抽奖_提亚马特.png", (250, 880, 430, 1024), (550, 894, 680, 1024), "特卡｜抽奖徽章 vs 角花"),
             ("4_特卡TOP3_提亚马特.png", (90, 770, 590, 900), (0, 894, 130, 1024), "特卡｜烫金签名 vs 角花"),
             ("2_稀有_艾琳娜.png", (250, 940, 430, 1024), (0, 0, 130, 130), "稀有｜银框底部宝石位 vs 银框角花")]
    for i, (f, el, cor, n) in enumerate(crops):
        im = Image.open(os.path.join(AFT, f)).convert("RGB")
        e = im.crop(el); c = im.crop(cor)
        e = e.resize((e.width * 2, e.height * 2), Image.LANCZOS); c = c.resize((c.width * 2, c.height * 2), Image.LANCZOS)
        h = max(e.height, c.height)
        s = Image.new("RGB", (e.width + c.width + 30, h + 50), (24, 20, 18)); dd = ImageDraw.Draw(s)
        dd.text((10, 8), n + "（同倍率 2x）", fill=(240, 230, 210), font=FNT)
        s.paste(e, (0, 46)); s.paste(c, (e.width + 30, 46))
        s.save(os.path.join(OUT, f"局部_{i + 1}_{n.split('｜')[0]}.png"), optimize=True)
    print("OK", OUT)


if __name__ == "__main__":
    main()
