# -*- coding: utf-8 -*-
"""艾琳娜 v7d QTE UI 第二版效果图（11-12 6c 接手）。复用 mock_ui_AB.py 的画法函数，补：
- 用户「多一些爱心、吻」：Q4 加飞吻小唇印、点中爆爱心+花瓣、长按爱心填满、滑动爱心逐颗点亮
- 修 00 留下的两处：B 版 QTE1 粒子贴左边被裁、B 版 QTE2 标签压护肩
产物 → v2_出图\：A_q1-4/B_q1-4/A_sub/B_sub、motion_*.png。只出图，不动视频和游戏包。"""
import math, os, random
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "mock_ui_AB.py"), encoding="utf-8").read().split("rows = []")[0]
G = {"__file__": os.path.join(HERE, "mock_ui_AB.py")}
exec(src, G)
W, H, S = G["W"], G["H"], G["S"]
heart_pts, glow, glyph, paste_c, text_c = G["heart_pts"], G["glow"], G["glyph"], G["paste_c"], G["text_c"]
ROSE, GOLD, WHITE, QTE = G["ROSE"], G["GOLD"], G["WHITE"], G["QTE"]
BASE = os.path.join(HERE, "底图")
OUT = os.path.join(HERE, "v2_出图"); os.makedirs(OUT, exist_ok=True)

# ---- 修 1：B 版粒子不出画（把 random 生成的粒子坐标夹进画面）----
_orig_poly = ImageDraw.ImageDraw.polygon
def _clamp_heart_pts(cx, cy, r, n=120, _f=heart_pts):
    m = r + 8 * S
    return _f(min(max(cx, m), W * S - m), min(max(cy, m), H * S - m), r, n)
G["heart_pts"] = _clamp_heart_pts

# ---- 修 2：B 版滑动标签放到圈左侧，避开护肩 ----
_place = G["place_label"]
def place_label(q, cx, cy, R, w_est):
    if q["kind"] == "swipe" and R > 34 * S:      # B 版传进来的 R = 34*1.15*S
        return cx - R * 1.6 - w_est / 2, cy - 14 * S
    return _place(q, cx, cy, R, w_est)
G["place_label"] = place_label

def lips_particles(L, cx, cy, n, seed, col=(255, 110, 150)):
    rnd = random.Random(seed)
    for k in range(n):
        a = -0.9 + k * 0.45 + rnd.random() * 0.2; rr = (70 + 26 * k) * S
        g = glyph("\U0001F48B", int((16 + rnd.random() * 8) * S), col)
        g.putalpha(g.split()[3].point(lambda v, f=0.9 - k * 0.2: int(v * f)))
        paste_c(L, g, cx + rr * math.cos(a), cy + rr * math.sin(a) - 20 * S)

def petals(L, cx, cy, R, n, phase, seed):
    rnd = random.Random(seed)
    for k in range(n):
        a = 2 * math.pi * k / n + rnd.random() * 0.5; rr = R * (1.4 + phase * 2.6) * (0.8 + rnd.random() * 0.4)
        px, py = cx + rr * math.cos(a), cy + rr * math.sin(a) + phase * 30 * S
        p = Image.new("RGBA", (int(26 * S), int(14 * S)), (0, 0, 0, 0))
        ImageDraw.Draw(p).ellipse([0, 0, p.width - 1, p.height - 1], fill=(255, 175, 200, int(230 * (1 - phase * 0.7))))
        p = p.rotate(rnd.random() * 180, expand=True); paste_c(L, p, px, py)

def draw(style, q):
    ui = (G["draw_A"] if style == "A" else G["draw_B"])(q)
    if q.get("kiss"):   # 飞吻：圈旁 3 颗小唇印往右上飘
        L = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
        lips_particles(L, q["pos"][0] * W * S, q["pos"][1] * H * S, 3, 5 if style == "A" else 9)
        ui.alpha_composite(L.resize((W, H), Image.LANCZOS))
    return ui

def tag(im, s, sz=24):
    d = ImageDraw.Draw(im); f = ImageFont.truetype(G["YAH"], sz)
    d.rectangle([0, 0, d.textlength(s, font=f) + 16, sz + 14], fill=(0, 0, 0, 200)); d.text((8, 4), s, font=f, fill=(255, 230, 120)); return im

for i, q in enumerate(QTE, 1):
    base = Image.open(os.path.join(BASE, f"clean_q{i}.png")).convert("RGBA")
    for st in "AB":
        im = base.copy(); im.alpha_composite(draw(st, q)); im.convert("RGB").save(os.path.join(OUT, f"{st}_q{i}.png"))
base = Image.open(os.path.join(BASE, "clean_sub.png")).convert("RGBA")
for st in "AB":
    im = base.copy(); im.alpha_composite(G["sub"]("艾琳娜", "……别走了。", st)); im.convert("RGB").save(os.path.join(OUT, f"{st}_sub.png"))

# ---------------- 最终版拼图（11-12 用户「搞一个推荐的最终版本就可以了」：只出 B 浪漫爱心 + p11 字幕）----------------
CAP = ["① 点按 · 牵起她的手", "② 下滑 · 褪下长裙", "③ 点按 · 抱住她", "④ 点按 · 吻她", "字幕（p11 样式）"]
ims = [Image.open(os.path.join(OUT, f"B_q{i}.png")) for i in range(1, 5)] + [Image.open(os.path.join(OUT, "A_sub.png"))]
cw, ch, top = 540, 960, 64
sheet = Image.new("RGB", (cw * 5 + 16 * 6, ch + top + 16), (18, 16, 20)); d = ImageDraw.Draw(sheet)
f = ImageFont.truetype(G["YAH"], 30)
for k, (im, c) in enumerate(zip(ims, CAP)):
    x = 16 + k * (cw + 16); sheet.paste(im.convert("RGB").resize((cw, ch), Image.LANCZOS), (x, top))
    d.text((x + cw / 2 - d.textlength(c, font=f) / 2, 14), c, font=f, fill=(255, 210, 225))
FINAL = os.path.join(HERE, "_FINAL_艾琳娜QTE界面_推荐版.png"); sheet.save(FINAL); print(FINAL, sheet.size)
