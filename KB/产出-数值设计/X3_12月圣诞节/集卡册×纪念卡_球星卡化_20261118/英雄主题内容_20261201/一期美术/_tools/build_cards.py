# -*- coding: utf-8 -*-
"""按选版表合成 15 张定稿卡面到 <英雄>/普通|稀有|传说.png，并拼 一期美术_总览.png。
选版表 PICK 是唯一真源（报告里的「选了哪一版」以此为准）。
用法：python -X utf8 build_cards.py
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
AIO = os.path.join(BASE, "AI原件")
sys.path.insert(0, HERE)
import compose  # noqa

ORDER = [("fletcher", "弗莱彻"), ("frost", "凌霜"), ("nightrose", "夜玫瑰"), ("liuliu", "柳柳"), ("hani", "哈妮")]
PICK = {
    "fletcher": {"common": "fletcher_common", "rare": "fletcher_rare", "legend": "fletcher_legend"},
    "frost": {"common": "frost_common", "rare": "frost_rare_v2", "legend": "frost_legend"},
    "nightrose": {"common": "nightrose_common_alt1", "rare": "nightrose_rare", "legend": "nightrose_legend"},
    "liuliu": {"common": "liuliu_common", "rare": "liuliu_rare_alt1", "legend": "liuliu_legend_alt1"},
    "hani": {"common": "hani_common", "rare": "hani_rare", "legend": "hani_legend"},
}
TN = {"common": "普通", "rare": "稀有", "legend": "传说"}


def serial(i):
    return f"No. {i:02d}/15"


def main():
    cards = []
    for hi, (h, cn) in enumerate(ORDER):
        for ti, t in enumerate(("common", "rare", "legend")):
            out = os.path.join(BASE, cn, TN[t] + ".png")
            compose.card(t, os.path.join(AIO, PICK[h][t] + ".png"), out, serial(hi * 3 + ti + 1))
            cards.append((cn, TN[t], out))
    # 总览：5 行（英雄）× 3 列（普/稀/传），每张 340×512 + 标签
    cw, ch, lab, gap = 340, 512, 40, 16
    W = 3 * cw + 4 * gap + 120
    H = 5 * (ch + lab) + 6 * gap + 60
    sheet = Image.new("RGB", (W, H), (22, 20, 28))
    d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 24)
    ft = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 30)
    d.text((gap, 14), "X3 圣诞收藏卡 · 英雄主题 一期 15 张（普通 / 稀有 / 传说）", font=ft, fill=(240, 220, 170))
    for k, (cn, tn, p) in enumerate(cards):
        r, c = divmod(k, 3)
        x = 120 + gap + c * (cw + gap); y = 60 + gap + r * (ch + lab + gap)
        if c == 0:
            d.text((gap, y + ch // 2 - 14), cn, font=f, fill=(240, 220, 170))
        sheet.paste(Image.open(p).resize((cw, ch), Image.LANCZOS), (x, y))
        d.text((x + cw // 2, y + ch + 6), tn + ("（动态）" if tn == "传说" else ""), font=f, fill=(220, 220, 230), anchor="ma")
    sheet.save(os.path.join(BASE, "一期美术_总览.png"), optimize=True)
    print("OK 总览", sheet.size)


if __name__ == "__main__":
    main()
