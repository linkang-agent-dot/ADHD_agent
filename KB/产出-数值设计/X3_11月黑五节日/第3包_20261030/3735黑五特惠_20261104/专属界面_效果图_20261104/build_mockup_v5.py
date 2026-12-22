# -*- coding: utf-8 -*-
"""v5（2026-11-04）：中间=AI 整图生成的开盖黑金宝箱（道具真装在箱里），上方档位图标加名称「精选礼箱/豪华礼箱/至尊礼箱」。
其余沿用 v4（三包装选档、额外%横幅、本档奖励格、现役购买按钮）。
用法: python -X utf8 build_mockup_v5.py  -> ./竖版图_v5/*.png ；候选挑图页 = 海妖期宝箱候选_挑图.html"""
import os, glob, base64, io, html
from PIL import Image, ImageDraw, ImageFilter
import build_mockup as v2
import build_mockup_v4 as v4
from build_mockup import fit, text, grey, W, H, PERIODS, TAGS

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "竖版图_v5"); os.makedirs(OUT, exist_ok=True)
GEN = os.path.join(ROOT, "生成图_v5")
TIER_NAMES = ["精选礼箱", "豪华礼箱", "至尊礼箱"]  # 用户 11-04 定 A 方案


def packagings(c, d, sel, sold, chest_img):
    """三档图标：名称在上、宝箱居中、价格签在下；选中=上浮+光圈+金底价格签+指示三角（同 v4）。
    暂用开盖宝箱缩小代替（合盖同款待生成）。"""
    xs = [190, 540, 890]; sizes = [175, 210, 245]; base_y = 470
    for i in range(3):
        x = xs[i]; s = sizes[i]; on = i == sel; bought = i in sold; lift = 16 if on else 0
        if on:
            halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(halo).ellipse([x - s * 0.75, base_y - s - 30 - lift, x + s * 0.75, base_y + 20 - lift], fill=(255, 205, 90, 170))
            c.alpha_composite(halo.filter(ImageFilter.GaussianBlur(28)))
        im = fit(chest_img, w=s)
        if bought:
            im = grey(im, 0.55)
        c.alpha_composite(im, (x - im.size[0] // 2, base_y - im.size[1] - lift))
        text(d, (x, 212), TIER_NAMES[i], 32, fill=(255, 226, 140) if on else ((160, 155, 145) if bought else (232, 218, 185)), anchor="mm", sw=3)
        pw, ph, py = 200, 52, base_y + 32
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        if bought:
            od.rounded_rectangle([x - pw // 2, py - ph // 2, x + pw // 2, py + ph // 2], 26, fill=(70, 70, 70, 235), outline=(150, 150, 150, 255), width=2)
        elif on:
            od.rounded_rectangle([x - pw // 2, py - ph // 2, x + pw // 2, py + ph // 2], 26, fill=(242, 196, 80, 255), outline=(255, 245, 200, 255), width=3)
        else:
            od.rounded_rectangle([x - pw // 2, py - ph // 2, x + pw // 2, py + ph // 2], 26, fill=(30, 22, 12, 235), outline=(215, 170, 80, 255), width=2)
        c.alpha_composite(ov)
        if bought:
            text(d, (x, py), "已购", 30, fill=(225, 225, 225), stroke=(50, 50, 50), anchor="mm", sw=2)
        else:
            text(d, (x, py), v4.PRICES[i], 32, fill=(70, 35, 0) if on else (255, 225, 140), stroke=(255, 240, 200) if on else (20, 10, 0), anchor="mm", sw=1 if on else 2)
        if on:
            d.polygon([(x - 16, py + 34), (x + 16, py + 34), (x, py + 52)], fill=(242, 196, 80))


def center_chest(c, chest_img, sold):
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([150, 600, 930, 1160], fill=(230, 170, 60, 150)); c.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
    im = fit(chest_img, w=620)
    if sold:
        im = grey(im, 0.6)
    c.alpha_composite(im, ((W - im.size[0]) // 2, 1150 - im.size[1]))


def page(k, sel, chest_path, sold=(), remain="1D 22:04:48", fn=None):
    chest = Image.open(chest_path).convert("RGBA")
    c = Image.new("RGBA", (W, H), (12, 10, 8, 255)); v2.background(c); d = ImageDraw.Draw(c)
    so = sel in sold
    v4.header(c, d, k, remain); packagings(c, d, sel, set(sold), chest)
    center_chest(c, chest, so); d = ImageDraw.Draw(c)
    v4.bonus_banner(c, d, TAGS[k], so, y0=1160); v4.reward_grid(c, d, k, sel, so, y0=1295); v4.buy(c, d, sel, so, by=1685)
    out = os.path.join(OUT, fn); c.convert("RGB").save(out); return out


def pick_page():
    fs = sorted(glob.glob(os.path.join(GEN, "海妖期", "*_clean.png")))
    def b64(im, w):
        im = im.convert("RGBA"); im = im.resize((w, int(im.size[1] * w / im.size[0])))
        bg = Image.new("RGBA", im.size, (18, 13, 8, 255)); bg.alpha_composite(im)
        bio = io.BytesIO(); bg.convert("RGB").save(bio, "JPEG", quality=88); return "data:image/jpeg;base64," + base64.b64encode(bio.getvalue()).decode()
    cands = "".join(f'<figure><img src="{b64(Image.open(f), 520)}"><figcaption>候选 {i + 1}（{html.escape(os.path.basename(f))}）</figcaption></figure>' for i, f in enumerate(fs))
    prev = [page("siren", 1, fs[0], fn="v5_海妖期_候选1放入界面.png")]
    pv = "".join(f'<figure><img src="{b64(Image.open(p), 540)}"><figcaption>放进界面的样子（用候选 1 示例；上方三档图标暂用同一张开盖箱缩小，合盖版待生成）</figcaption></figure>' for p in prev)
    page_html = f'''<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>海妖期宝箱候选</title><style>
:root{{--bg:#151210;--fg:#f2e6cc;--mut:#b9ab8c;--gold:#e8c26a;--card:#211b15}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 "Microsoft YaHei",sans-serif}} main{{max-width:1180px;margin:0 auto;padding:24px 16px}}
h1{{color:var(--gold);font-size:24px;margin:0 0 6px}} h2{{color:var(--gold);font-size:18px;margin:0 0 8px}} .sub{{color:var(--mut)}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px}} figure{{margin:0;background:var(--card);border:1px solid #4a3b22;border-radius:10px;padding:10px}}
figure img{{width:100%;border-radius:6px}} figcaption{{color:var(--mut);font-size:14px;margin-top:6px}} section{{margin:18px 0}}
</style></head><body><main><h1>海妖期 · 黑金宝箱候选（挑 1 张）</h1>
<p class="sub">AI 整图生成：黑金宝箱，驯养经验（皮鞭＋卷轴）、渊海秘币、钻石、VIP 金贝壳装在箱里、从箱口溢出。已抠成透明底并去掉绿边（此页铺黑底展示）。都已检查：鞭子只有一条、没有多余道具、没有文字。</p>
<section><div class="grid">{cands}</div></section><section><h2>放进 v5 界面的样子</h2><div class="grid">{pv}</div></section></main></body></html>'''
    out = os.path.join(ROOT, "海妖期宝箱候选_挑图.html"); open(out, "w", encoding="utf-8").write(page_html); return out


if __name__ == "__main__":
    print(pick_page())
