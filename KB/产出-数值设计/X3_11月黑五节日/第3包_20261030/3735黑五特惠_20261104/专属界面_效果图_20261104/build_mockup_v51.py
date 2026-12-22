# -*- coding: utf-8 -*-
"""v5.1（2026-11-04）：上半部商店场景化（用户：「宝箱可以放在一个商店场景里面…不要跟表格一样」
「本档奖励有一个聚光灯照着就行了，下面奖励ICON是UI，不好融入场景的」）。
- 场景底图 = AI 生成黑五黑金商店（生成图_v5/场景底图/黑五商店场景_s2.png），后墙三格展示龛放三档礼箱，中央展台放本档大宝箱；
  在「展示架下沿~展台」之间插入 220px 墙面（纵向拉伸 y650~700 那段），让大宝箱不挡中间那格。
- 当前档 = 顶灯一束聚光灯照着该格（程序画的光锥，落地需美术出一张光锥贴图）。
- 档位名称+价签 = 展示架前沿一排；额外% = 柜台正面招牌（底图自带雕花面板，叠文字）。
- 下方奖励 = 现役 UI 道具格（品质框+图标+数量），每行最多 5 个，3~8 个自动折行；柜台下沿接奖励底板。
- 购买按钮 = X3 现役格式（同 v4/v5）。
用法: python -X utf8 build_mockup_v51.py -> ./竖版图_v51/*.png + v51 对照页"""
import os, io, base64, html
from PIL import Image, ImageDraw, ImageFilter
import build_mockup as v2
import build_mockup_v4 as v4
import build_mockup_v5 as v5
from build_mockup import L, fit, text, grey, W, H, PERIODS

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "竖版图_v51"); os.makedirs(OUT, exist_ok=True)
GEN = os.path.join(ROOT, "生成图_v5")
SCENE = os.path.join(GEN, "场景底图", "黑五商店场景_s2.png")
CHEST = os.path.join(GEN, "海妖期", "海妖期_宝箱_c1_clean.png")
INSERT = 220            # 插入墙面高度
NICHE_X = [234, 540, 846]  # 三格展示龛中心（1080 宽）
NICHE_FLOOR = 585       # 龛内垫台顶面 y
EXTRA = {"siren": "+233%", "hero": "+XXX%", "ship": "+XXX%"}  # 额外%（v7 高频纯包口径：海妖 ROI 3.33；英雄/船只待定数）


def scene_bg():
    im = Image.open(SCENE).convert("RGBA").resize((W, H), Image.LANCZOS)
    top = im.crop((0, 0, W, 650)); band = im.crop((0, 650, W, 700)).resize((W, 50 + INSERT), Image.BICUBIC); low = im.crop((0, 700, W, H - INSERT))
    c = Image.new("RGBA", (W, H), (10, 8, 6, 255)); c.alpha_composite(top, (0, 0)); c.alpha_composite(band, (0, 650)); c.alpha_composite(low, (0, 700 + INSERT))
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(shade)
    for y in range(0, 210):  # 顶部压暗给标题
        sd.line([(0, y), (W, y)], fill=(6, 4, 2, int(200 * (1 - y / 210))))
    c.alpha_composite(shade)
    return c


def spotlight(c, x):
    """顶灯 → 选中格的光锥（落地美术件：光锥贴图，可拉伸）。"""
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.polygon([(x - 40, 40), (x + 40, 40), (x + 170, NICHE_FLOOR + 30), (x - 170, NICHE_FLOOR + 30)], fill=(255, 225, 140, 70))
    od.ellipse([x - 150, NICHE_FLOOR - 10, x + 150, NICHE_FLOOR + 45], fill=(255, 230, 150, 120))
    c.alpha_composite(ov.filter(ImageFilter.GaussianBlur(14)))


def niches(c, d, sel, sold, chest):
    for i, x in enumerate(NICHE_X):
        on = i == sel; bought = i in sold
        if on:
            spotlight(c, x)
        im = fit(chest, w=[170, 190, 210][i])
        if bought: im = grey(im, 0.55)
        elif not on:  # 未选：稍暗但清楚可点
            dark = Image.new("RGBA", im.size, (0, 0, 0, 0)); im = Image.blend(im, Image.composite(Image.new("RGBA", im.size, (0, 0, 0, 255)), im, im.getchannel("A")).convert("RGBA"), 0.18)
        c.alpha_composite(im, (x - im.size[0] // 2, NICHE_FLOOR + 10 - im.size[1]))
        # 名称牌 + 价签（展示架前沿 y≈600~660）
        nm = v5.TIER_NAMES[i]
        plate = Image.new("RGBA", (W, H), (0, 0, 0, 0)); pd = ImageDraw.Draw(plate)
        pw, py = 250, 640
        pd.rounded_rectangle([x - pw // 2, py - 30, x + pw // 2, py + 30], 12, fill=(20, 14, 6, 235) if not on else (60, 40, 10, 245),
                             outline=(255, 214, 110, 255) if on else (170, 135, 70, 255), width=3 if on else 2)
        c.alpha_composite(plate)
        lbl = "已购" if bought else f"{nm} {v4.PRICES[i]}"
        text(d, (x, py), lbl, 26, fill=(255, 230, 150) if on else ((170, 170, 170) if bought else (235, 220, 185)), anchor="mm", sw=2)
        if on:
            d.polygon([(x - 14, py + 34), (x + 14, py + 34), (x, py + 50)], fill=(255, 214, 110))


def podium_chest(c, chest, sold):
    im = fit(chest, w=330)
    if sold: im = grey(im, 0.6)
    c.alpha_composite(im, ((W - im.size[0]) // 2, 1000 - im.size[1]))


def sign(c, d, extra, sold):
    """柜台正面招牌：底图自带雕花面板（y≈1000~1120 插入后），叠一块黑金招牌字。"""
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.rounded_rectangle([250, 1150, 830, 1240], 14, fill=(14, 10, 6, 225), outline=(230, 190, 100, 255), width=3)
    c.alpha_composite(ov)
    text(d, (420, 1196), "额外", 38, fill=(255, 235, 190), stroke=(40, 20, 5), anchor="mm", sw=3)
    text(d, (610, 1194), extra, 66, fill=(255, 220, 110) if not sold else (180, 180, 180), stroke=(60, 25, 0), anchor="mm", sw=5)


def reward_panel(c, d, items, sold, y0=1290):
    """现役 UI 格子；每行最多 5 个，3~8 个自动折行；面板顶边接柜台下沿。"""
    n = len(items); per = 5 if n > 4 else n; rows = (n + per - 1) // per
    cell = 118 if n > 5 else (150 if n > 4 else 170); gap = 22; rowh = cell + 38
    hgt = 70 + rows * rowh + 10
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.rectangle([40, y0, W - 40, y0 + hgt], fill=(14, 10, 6, 240))
    od.line([(40, y0), (W - 40, y0)], fill=(230, 190, 100, 255), width=4)
    od.rectangle([40, y0, W - 40, y0 + hgt], outline=(150, 115, 55, 255), width=2)
    c.alpha_composite(ov)
    text(d, (W // 2, y0 + 34), "本档奖励", 30, fill=(255, 226, 150), anchor="mm", sw=2)
    for r in range(rows):
        row = items[r * per:(r + 1) * per]; k = len(row)
        sx = (W - (k * cell + (k - 1) * gap)) // 2
        for j, (ic, fr, num, name) in enumerate(row):
            x = sx + j * (cell + gap); y = y0 + 64 + r * rowh
            tile = Image.new("RGBA", (cell, cell)); tile.alpha_composite(fit(L(fr), w=cell))
            icn = fit(L(ic), w=int(cell * 0.82)); tile.alpha_composite(icn, ((cell - icn.size[0]) // 2, (cell - icn.size[1]) // 2))
            if sold: tile = grey(tile)
            c.alpha_composite(tile, (x, y))
            text(d, (x + cell - 8, y + cell - 8), "x" + num, 28, fill=(255, 255, 255), anchor="rs", sw=4)
            text(d, (x + cell // 2, y + cell + 18), name, 20, fill=(225, 210, 180), anchor="mm", sw=0, b=False)
    return y0 + hgt


def page(k, sel, items, sold=(), remain="1D 22:04:48", fn=None):
    chest = Image.open(CHEST).convert("RGBA")
    c = scene_bg(); d = ImageDraw.Draw(c); so = sel in sold
    v4.header(c, d, k, remain)
    niches(c, d, sel, set(sold), chest); podium_chest(c, chest, so); d = ImageDraw.Draw(c)
    sign(c, d, EXTRA[k], so)
    bottom = reward_panel(c, d, items, so)
    v4.buy(c, d, sel, so, by=min(max(bottom + 62, 1690), H - 178))
    out = os.path.join(OUT, fn); c.convert("RGB").save(out); return out


SIREN = [("siren_exp", "fr_white", "140万", "驯养经验"), ("siren_coin", "fr_gold", "12", "渊海秘币"), ("gem", "fr_gold", "25,000", "钻石"), ("vip", "fr_blue", "250", "100 VIP点数")]
EIGHT = SIREN + [("hero_token", "fr_gold", "5", "万能传奇信物"), ("adv_exp", "fr_white", "30,000", "冒险阅历"), ("wood_hi", "fr_purple", "300", "高级木板"), ("skill_frag", "fr_gold", "10", "技能碎片")]
THREE = SIREN[:3]


def b64(p, w):
    im = Image.open(p).convert("RGB"); im = im.resize((w, int(im.size[1] * w / im.size[0])))
    bio = io.BytesIO(); im.save(bio, "JPEG", quality=86); return "data:image/jpeg;base64," + base64.b64encode(bio.getvalue()).decode()


def review():
    a = page("siren", 1, SIREN, fn="01_海妖期_选49档_4个奖励.png")
    b = page("siren", 0, THREE, fn="02_海妖期_选19档_3个奖励.png")
    e = page("siren", 2, EIGHT, fn="03_奖励8个时_自动折两行.png")
    s = page("siren", 0, SIREN, sold=(0,), fn="04_19档本期已购.png")
    v5img = os.path.join(ROOT, "竖版图_v5", "v5_海妖期_候选1放入界面.png")
    figs = lambda ps: "".join(f'<figure><img src="{b64(p, 540)}"><figcaption>{html.escape(cap)}</figcaption></figure>' for p, cap in ps)
    assets = [("黑五商店场景底图", "AI 新生成", "1080×1920 实底 JPG/PNG（原图 1152×2048）", "不透明；不需九宫格。拼法：上段原样、展示架下沿到展台之间那段墙面在 UGUI 里用一张可纵向拉伸的墙面条（从底图切 y650~700）"),
              ("黑金宝箱（海妖期）", "AI 新生成", "2048×2048 透明 PNG（游戏内按 512 用）", "透明；不九宫格。英雄/船只期待清单确认后生成"),
              ("合盖黑金宝箱（三档图标）", "待生成", "512×512 透明", "目前用开盖宝箱顶替"),
              ("聚光灯光锥", "待美术出（效果图里程序画）", "约 340×600 透明 PNG，Additive", "纵向可拉伸；UGUI 跟随选中档移动"),
              ("档位名称牌 / 招牌底板", "程序画，落地建议九宫格", "名称牌 250×60、招牌 580×90", "九宫格：四角 16px 金边，中段拉伸"),
              ("奖励格、品质框、道具图标、购买按钮、VIP 胶囊、关闭按钮", "现役件", "—", "直接复用（UIItem 品质框 + 现役礼包按钮）")]
    trs = "".join(f"<tr><td>{html.escape(a)}</td><td>{html.escape(b)}</td><td>{html.escape(c)}</td><td class=l>{html.escape(d)}</td></tr>" for a, b, c, d in assets)
    page_html = f'''<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>黑五特惠 v5.1</title><style>
:root{{--bg:#151210;--fg:#f2e6cc;--mut:#b9ab8c;--gold:#e8c26a;--card:#211b15}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 "Microsoft YaHei",sans-serif}} main{{max-width:1180px;margin:0 auto;padding:24px 16px}}
h1{{color:var(--gold);font-size:24px;margin:0 0 6px}} h2{{color:var(--gold);font-size:18px;margin:16px 0 8px}} .sub{{color:var(--mut)}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:14px}} figure{{margin:0;background:var(--card);border:1px solid #4a3b22;border-radius:10px;padding:10px}}
figure img{{width:100%;border-radius:6px}} figcaption{{color:var(--mut);font-size:14px;margin-top:6px}}
.wrap{{overflow-x:auto}} table{{border-collapse:collapse;width:100%;min-width:640px}} td,th{{border:1px solid #4a3b22;padding:6px 10px;vertical-align:top}} th{{color:var(--gold);text-align:left}} td.l{{min-width:240px}}
</style></head><body><main><h1>黑五特惠 · 效果图 v5.1（商店场景化）</h1>
<p class=sub>按用户意见：宝箱放进黑五商店场景，本档用一束聚光灯照着；下方奖励保持 UI 格子；额外% 做成柜台招牌。额外% 的数字待数值定稿（图上海妖期按 v7 高频纯包口径 ROI 3.33 → +233%）。</p>
<h2>v5 → v5.1 对照</h2><div class=grid>{figs([(v5img, "v5：黑金底 + 三个包装 + 中央宝箱"), (a, "v5.1：商店场景，三档礼箱陈列在展示龛，选中档（豪华）聚光灯照着，大宝箱在展台，额外% 在柜台招牌")])}</div>
<h2>奖励数量变化时怎么摆（3~8 个）</h2><div class=grid>{figs([(b, "3 个奖励：一行居中，格子放大"), (a, "4 个奖励：一行"), (e, "8 个奖励：每行最多 5 个，自动折两行，面板和按钮跟着下移"), (s, "已购档：礼箱压暗、名称牌改「已购」、按钮变灰")])}</div>
<h2>元素来源与新生成件清单</h2><div class=wrap><table><tr><th>元素</th><th>来源</th><th>尺寸</th><th>透明 / 九宫格 / UGUI 拼法</th></tr>{trs}</table></div>
</main></body></html>'''
    out = os.path.join(ROOT, "黑五特惠专属界面_效果图_v51.html"); open(out, "w", encoding="utf-8").write(page_html); return out


if __name__ == "__main__":
    print(review())
