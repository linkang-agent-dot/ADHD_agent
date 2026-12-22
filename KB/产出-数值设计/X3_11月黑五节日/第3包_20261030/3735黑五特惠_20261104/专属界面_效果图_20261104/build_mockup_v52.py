# -*- coding: utf-8 -*-
"""v5.2（2026-11-04）：在 v5.1 商店场景上换成定稿件。
- 三格展示龛 = 三档合盖黑金宝箱（精选→豪华→至尊，AI 生成，同海妖定稿宝箱画风）
- 中央展台 = 本期开盖大宝箱：海妖=候选1（用户定）；英雄/船只=各 4 张候选待挑（默认 c1）
- 选中档：光锥加强 + 未选两格压暗（leader 11-04：19 档那张看不出照哪格）
- 招牌额外% = 定稿值（已落 !5084）；奖励格 = 定稿内容（!4997 v8）
用法: python -X utf8 build_mockup_v52.py -> ./竖版图_v52/*.png + 黑五特惠专属界面_效果图_v52.html"""
import os, io, base64, html
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import build_mockup as v2
import build_mockup_v4 as v4
import build_mockup_v5 as v5
import build_mockup_v51 as v51
from build_mockup import L, fit, text, grey, W, H

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "竖版图_v52"); os.makedirs(OUT, exist_ok=True)
GEN = os.path.join(ROOT, "生成图_v5")
CLOSED = [os.path.join(GEN, "合盖宝箱", f"合盖_{n}_clean.png") for n in ("精选", "豪华", "至尊")]
OPEN = {"siren": os.path.join(GEN, "海妖期", "海妖期_宝箱_c1_alt1_clean.png"),
        "hero": os.path.join(GEN, "英雄期", "英雄期_宝箱_c1_clean.png"),
        "ship": os.path.join(GEN, "船只期", "船只期_宝箱_c1_clean.png")}
EXTRA = {"siren": ["+2199%"] * 3, "hero": ["+3903%", "+3883%", "+3863%"], "ship": ["+3042%", "+3113%", "+3172%"]}
v2.SRC.update({"skill_book": v2.SP + r"\ItemIconsHigh\icon_Skill_Book_1_3.png",
               "ship_coop": v2.SP + r"\ShipModification\ShipSkillIcon\img_cm_ship_skill_14_1.png",
               "ship_barrier": v2.SP + r"\ShipModification\ShipSkillIcon\img_cm_ship_skill_4_1.png"})
GEMS = ["10,000", "25,000", "50,000"]; VIPS = ["100", "250", "500"]
ITEMS = {
    "siren": [[("siren_exp", "fr_white", e, "驯养经验"), ("siren_coin", "fr_gold", c, "渊海秘币"), ("gem", "fr_gold", g, "钻石"), ("vip", "fr_blue", v, "100 VIP点数")]
              for e, c, g, v in zip(["56万", "140万", "280万"], ["14", "35", "70"], GEMS, VIPS)],
    "hero": [[("hero_token", "fr_gold", t, "万能传奇信物"), ("skill_book", "fr_gold", b, "传奇技能书"), ("adv_exp", "fr_white", a, "冒险阅历"), ("gem", "fr_gold", g, "钻石"), ("vip", "fr_blue", v, "100 VIP点数")]
             for t, b, a, g, v in zip(["56", "140", "280"], ["12", "30", "60"], ["12,000", "30,000", "60,000"], GEMS, VIPS)],
    "ship": [[("ship_coop", "fr_gold", s, "同舟共济碎片"), ("ship_barrier", "fr_gold", f, "航海屏障碎片"), ("wood_hi", "fr_purple", w, "高级木板"), ("gem", "fr_gold", g, "钻石"), ("vip", "fr_blue", v, "100 VIP点数")]
             for s, f, w, g, v in zip(["24", "60", "120"], ["33", "83", "166"], ["300", "800", "1,700"], GEMS, VIPS)],
}


def spotlight(c, x):
    """加强版光锥：更亮、两层（外柔光+内亮芯），落点亮斑。"""
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.polygon([(x - 46, 40), (x + 46, 40), (x + 180, v51.NICHE_FLOOR + 30), (x - 180, v51.NICHE_FLOOR + 30)], fill=(255, 226, 140, 120))
    od.polygon([(x - 22, 40), (x + 22, 40), (x + 95, v51.NICHE_FLOOR + 20), (x - 95, v51.NICHE_FLOOR + 20)], fill=(255, 240, 190, 110))
    od.ellipse([x - 160, v51.NICHE_FLOOR - 14, x + 160, v51.NICHE_FLOOR + 50], fill=(255, 236, 170, 170))
    c.alpha_composite(ov.filter(ImageFilter.GaussianBlur(12)))


def niches(c, d, sel, sold):
    # 先压暗未选中的两格龛（整块区域半透明黑）
    for i, x in enumerate(v51.NICHE_X):
        if i != sel:
            sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(sh).rounded_rectangle([x - 150, 300, x + 150, 620], 30, fill=(0, 0, 0, 120))
            c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    spotlight(c, v51.NICHE_X[sel])
    for i, x in enumerate(v51.NICHE_X):
        on = i == sel; bought = i in sold
        im = fit(Image.open(CLOSED[i]).convert("RGBA"), w=[180, 200, 220][i])
        if bought: im = grey(im, 0.55)
        elif not on: im = ImageEnhance.Brightness(im).enhance(0.62)
        c.alpha_composite(im, (x - im.size[0] // 2, v51.NICHE_FLOOR + 14 - im.size[1]))
        plate = Image.new("RGBA", (W, H), (0, 0, 0, 0)); pd = ImageDraw.Draw(plate); pw, py = 250, 640
        pd.rounded_rectangle([x - pw // 2, py - 30, x + pw // 2, py + 30], 12, fill=(60, 40, 10, 245) if on else (16, 12, 6, 235),
                             outline=(255, 220, 120, 255) if on else (130, 105, 60, 255), width=4 if on else 2)
        c.alpha_composite(plate)
        lbl = "已购" if bought else f"{v5.TIER_NAMES[i]} {v4.PRICES[i]}"
        text(d, (x, py), lbl, 26, fill=(255, 232, 150) if on else ((150, 150, 150) if bought else (190, 175, 145)), anchor="mm", sw=2)
        if on:
            d.polygon([(x - 14, py + 34), (x + 14, py + 34), (x, py + 50)], fill=(255, 220, 120))


def page(k, sel, sold=(), remain="1D 22:04:48", fn=None):
    c = v51.scene_bg(); d = ImageDraw.Draw(c); so = sel in sold
    v4.header(c, d, k, remain)
    niches(c, d, sel, set(sold)); v51.podium_chest(c, Image.open(OPEN[k]).convert("RGBA"), so); d = ImageDraw.Draw(c)
    v51.sign(c, d, EXTRA[k][sel], so)
    bottom = v51.reward_panel(c, d, ITEMS[k][sel], so)
    v4.buy(c, d, sel, so, by=min(max(bottom + 62, 1690), H - 178))
    out = os.path.join(OUT, fn); c.convert("RGB").save(out); return out


def b64(p, w, bg=None):
    im = Image.open(p).convert("RGBA"); im = im.resize((w, int(im.size[1] * w / im.size[0])))
    if bg: base = Image.new("RGBA", im.size, bg); base.alpha_composite(im); im = base
    bio = io.BytesIO(); im.convert("RGB").save(bio, "JPEG", quality=86); return "data:image/jpeg;base64," + base64.b64encode(bio.getvalue()).decode()


def review():
    pages = [(page("siren", 1, fn="01_海妖期_选豪华49.png"), "海妖期 · 选豪华礼箱 $49.99（大宝箱=已定候选1）"),
             (page("hero", 2, remain="2D 13:40:05", fn="02_英雄期_选至尊99.png"), "英雄期 · 选至尊礼箱 $99.99（大宝箱暂用候选1）"),
             (page("ship", 0, sold=(0,), remain="0D 15:20:31", fn="03_船只期_精选已购.png"), "船只期 · 精选已购（大宝箱暂用候选1）"),
             (page("ship", 1, remain="0D 15:20:31", fn="04_船只期_选豪华49.png"), "船只期 · 选豪华礼箱 $49.99")]
    figs = "".join(f'<figure><img src="{b64(p, 520)}"><figcaption>{html.escape(c)}</figcaption></figure>' for p, c in pages)
    def cands(folder, prefix):
        import glob
        fs = sorted(glob.glob(os.path.join(GEN, folder, prefix + "*_clean.png")))
        return "".join(f'<figure><img src="{b64(f, 300, (18, 13, 8, 255))}"><figcaption>候选 {i + 1}：{html.escape(os.path.basename(f))}</figcaption></figure>' for i, f in enumerate(fs))
    pg = f'''<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>黑五特惠 v5.2</title><style>
:root{{--bg:#151210;--fg:#f2e6cc;--mut:#b9ab8c;--gold:#e8c26a;--card:#211b15}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 "Microsoft YaHei",sans-serif}} main{{max-width:1180px;margin:0 auto;padding:24px 16px}}
h1{{color:var(--gold);font-size:24px;margin:0 0 6px}} h2{{color:var(--gold);font-size:18px;margin:18px 0 8px}} .sub{{color:var(--mut)}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px}} figure{{margin:0;background:var(--card);border:1px solid #4a3b22;border-radius:10px;padding:10px}}
figure img{{width:100%;border-radius:6px}} figcaption{{color:var(--mut);font-size:14px;margin-top:6px}}
</style></head><body><main><h1>黑五特惠 · 效果图 v5.2（定稿件替换）</h1>
<p class=sub>三格展示龛换成三档合盖宝箱（精选→豪华→至尊逐级升级）；选中档光锥加强、未选两格压暗；招牌额外% 和奖励格都是定稿数（已落 !4997 / !5084）。英雄期、船只期的中央大宝箱各有 4 张候选，请各挑 1 张。</p>
<h2>界面</h2><div class=grid>{figs}</div>
<h2>英雄期大宝箱候选（挑 1 张）</h2><div class=grid>{cands("英雄期", "英雄期_宝箱_")}</div>
<h2>船只期大宝箱候选（挑 1 张）</h2><div class=grid>{cands("船只期", "船只期_宝箱_")}</div>
<h2>三档合盖宝箱（每档 2 张，图上用的是第 1 张）</h2><div class=grid>{cands("合盖宝箱", "合盖_精选")}{cands("合盖宝箱", "合盖_豪华")}{cands("合盖宝箱", "合盖_至尊")}</div>
</main></body></html>'''
    out = os.path.join(ROOT, "黑五特惠专属界面_效果图_v52.html"); open(out, "w", encoding="utf-8").write(pg); return out


if __name__ == "__main__":
    print(review())
