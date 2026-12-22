# -*- coding: utf-8 -*-
"""互动视频审片版：把「浪漫·爱心」QTE 新界面（用户 11-12 认可的推荐版）做成动效叠到干净底片上。

用法：
  1) 先出干净底片（定格、声音照旧，不叠旧提示和字幕）：
     ONEPIECE_NO_UI=1 python x3_onepiece_build.py <plan.json> <clean.mp4>
  2) python x3_qte_ui_overlay.py <clean.mp4> <clean.mp4.json> <out.mp4> [--speaker 艾琳娜] [--labels 牵起她的手,褪下长裙,抱住她,吻她]
     11-12 加（星璃 v1.3e 用，不给=旧行为、艾琳娜 v7e 结果不变）：--sides below,below,left（照游戏 json hintSide）、
     --hold-sec 1.0（长按：定格末尾心形从下往上填满+冒小心）；上滑（p1 在框上方）轨迹沿 p0→p1 方向画。

时间全部读 clean.mp4.json（x3_onepiece_build 的产物）：QTE 的 out_t0/freeze/kind/p0/p1，字幕按 _extra 顺延。音频原样拷贝。
动效参数 = 效果图目录里的 _素材清单_QTE界面推荐版_给播放器.md：呼吸 1.2s（0.92↔1.08）、12 颗环绕小爱心上飘循环 1.6s、
定格结束=点中 → 0.45s 爆 26 心 + 14 花瓣 + 心形描边外扩；下滑 28 个光点流动、末端一颗心；吻：3 颗小唇印上飘（点中再飞 3 颗）。
字幕照 p11：金色小名字 + 细金线 + 白字居中、无底框，位置 0.80H；玩家句浅蓝灰、无名字。
只是审片示意，游戏里由 QTE 播放器按素材清单画，游戏包不动。
"""
import argparse, json, math, os, random, shutil, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 720, 1280, 24
EMO, YAH, KAI = r"C:\Windows\Fonts\seguiemj.ttf", r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simkai.ttf"
ROSE, GOLD, WHITE, PINKL = (255, 150, 180), (232, 200, 140), (255, 255, 255), (255, 210, 225)
R = 34                       # 提示框基准半径（720 宽下，与效果图一致）
ICON = {"hand": "\u270B", "hug": "\U0001F91D", "kiss": "\U0001F48B"}


def heart_pts(cx, cy, r, n=120):
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        out.append((cx + x * r / 16, cy - y * r / 16))
    return out


def glow(layer, rad, strength):
    g = layer.filter(ImageFilter.GaussianBlur(rad))
    g.putalpha(g.split()[3].point(lambda v: min(255, int(v * strength))))
    return g


def glyph(ch, size, color):
    f = ImageFont.truetype(EMO, size)
    im = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((size // 2, size // 3), ch, font=f, fill=color + (255,))
    return im.crop(im.getbbox())


def paste_c(base, im, cx, cy):
    base.alpha_composite(im, (int(round(cx - im.width / 2)), int(round(cy - im.height / 2))))


def with_alpha(im, a):
    if a >= 0.999:
        return im
    im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * max(0.0, a))))
    return im


# ---------- 小 sprite（4 倍画、带光晕、缩回）----------
_cache = {}
def sprite(kind, size, color=ROSE):
    key = (kind, size, color)
    if key in _cache:
        return _cache[key]
    s = 4; pad = size * 2; c = pad * s / 2
    L = Image.new("RGBA", (pad * s, pad * s), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if kind == "heart":
        d.polygon(heart_pts(c, c, size * s / 2), fill=color + (255,))
    elif kind == "dot":
        r = size * s / 2; d.ellipse([c - r, c - r, c + r, c + r], fill=color + (255,))
    elif kind == "petal":
        d.ellipse([c - size * s, c - size * s * 0.27, c + size * s, c + size * s * 0.27], fill=color + (255,))
    elif kind == "lips":
        paste_c(L, glyph(ICON["kiss"], int(size * s), color), c, c)
    g = glow(L, 3 * s, 1.3); g.alpha_composite(L)
    _cache[key] = g.resize((pad, pad), Image.LANCZOS)
    return _cache[key]


def petal(size, ang):
    key = ("petalrot", size, int(ang) // 30)
    if key not in _cache:
        _cache[key] = sprite("petal", size, (255, 175, 200)).rotate(int(ang) // 30 * 30, expand=True, resample=Image.BICUBIC)
    return _cache[key]


# ---------- 静态层：心形框 + 图标（会呼吸）、标签（不动）----------
def core_layer(icon):
    S = 2; box = 220; c = box * S / 2
    L = Image.new("RGBA", (box * S, box * S), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    hp = heart_pts(c, c, R * S * 1.25)
    d.polygon(hp, fill=ROSE + (70,))
    d.line(hp + [hp[0]], fill=PINKL + (255,), width=3 * S)
    hp2 = heart_pts(c, c - 2 * S, R * S * 1.55); d.line(hp2 + [hp2[0]], fill=GOLD + (150,), width=1 * S)
    if icon == "kiss":
        paste_c(L, glyph(ICON["kiss"], 40 * S, (255, 90, 140)), c, c - 2 * S)
    else:
        paste_c(L, glyph(ICON[icon], (34 if icon == "hug" else 32) * S, WHITE), c, c - 4 * S)
    g = glow(L, 12 * S, 1.6); g.alpha_composite(L)
    return g.resize((box, box), Image.LANCZOS)


def outline_layer():
    S = 2; box = 400; c = box * S / 2
    L = Image.new("RGBA", (box * S, box * S), (0, 0, 0, 0))
    hp = heart_pts(c, c, 150 * S); ImageDraw.Draw(L).line(hp + [hp[0]], fill=PINKL + (255,), width=4 * S)
    g = glow(L, 8 * S, 1.4); g.alpha_composite(L)
    return g.resize((box, box), Image.LANCZOS)        # 心形半径 150px，用时按需要缩放


def label_layer(text, cx, cy, kind, kiss, side=None):
    """位置规则同效果图（mock_ui_AB.place_label + v2 修正：下滑标签放左侧避开护肩）。
    side=游戏 json 的 hintSide（below/left/right），给了就照它放；不给=旧规则（吻右、下滑左、其余下）。"""
    S = 2; L = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    f = ImageFont.truetype(KAI, 31 * S); w = d.textlength(text, font=f); west = w + 44 * S
    Rb = R * 1.15 * S; X, Y = cx * S, cy * S
    if side == "left":
        lx, ty = X - Rb * 1.6 - west / 2, Y - 14 * S
    elif side == "right":
        lx, ty = X + Rb * 1.6 + west / 2, Y - 14 * S
    elif side == "below":
        lx, ty = min(max(X, west / 2 + 18 * S), W * S - west / 2 - 18 * S), Y + Rb * 1.8
    elif kiss:
        lx, ty = X + Rb * 1.6 + west / 2, Y - 14 * S
    elif kind == "swipe":
        lx, ty = X - Rb * 1.6 - west / 2, Y - 14 * S
    else:
        lx, ty = min(max(X, west / 2 + 18 * S), W * S - west / 2 - 18 * S), Y + Rb * 1.8
    for dy in (2, 3):
        d.text((lx - w / 2, ty + dy * S / 2), text, font=f, fill=(0, 0, 0, 110))
    d.text((lx - w / 2, ty), text, font=f, fill=(255, 236, 242, 255))
    for sx in (-1, 1):
        paste_c(L, glyph("\u2764", 14 * S, ROSE), lx + sx * (w / 2 + 16 * S), ty + 17 * S)
    span = int(w + 60 * S)
    for i in range(span):
        a = int(200 * math.sin(math.pi * i / span)); x = lx - span / 2 + i
        d.point((x, ty + 46 * S), fill=GOLD + (a,)); d.point((x, ty + 47 * S), fill=GOLD + (a,))
    return L.resize((W, H), Image.LANCZOS)


def sub_layer(text, speaker):
    S = 2; L = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    y = int(H * S * 0.80); cx = W * S / 2
    ft = ImageFont.truetype(YAH, 27 * S)
    if speaker:
        d.text((cx - 110 * S, y), speaker, font=ImageFont.truetype(YAH, 19 * S), fill=GOLD + (255,))
        d.line([(cx - 110 * S, y + 30 * S), (cx + 40 * S, y + 30 * S)], fill=GOLD + (200,), width=1 * S)
    col = WHITE + (250,) if speaker else (214, 226, 240, 250)
    w = d.textlength(text, font=ft)
    sh = Image.new("RGBA", L.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((cx - w / 2 + 2, y + 44 * S), text, font=ft, fill=(0, 0, 0, 190))
    L = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3 * S)), L)
    ImageDraw.Draw(L).text((cx - w / 2, y + 42 * S), text, font=ft, fill=col)
    return L.resize((W, H), Image.LANCZOS)


def clampxy(x, y, m=12):
    return min(max(x, m), W - m), min(max(y, m), H - m)


def fill_layer(core_w):
    """长按填充用：与 core_layer 同尺寸的实心心形（再按进度从下往上裁）。返回 (图, 心形上沿y, 下沿y)。"""
    S = 2; box = core_w; c = box * S / 2
    L = Image.new("RGBA", (box * S, box * S), (0, 0, 0, 0))
    hp = heart_pts(c, c, R * S * 1.25 - 3 * S); ImageDraw.Draw(L).polygon(hp, fill=(245, 85, 145, 235))
    ys = [y for _, y in hp]
    return L.resize((box, box), Image.LANCZOS), min(ys) / S, max(ys) / S


class Q:
    def __init__(self, q, label, kiss_up=0, side=None, hold_sec=1.0, kiss_dx=0):
        self.kind = q["kind"]; self.t0 = q["out_t0"]
        self.t_end = self.t0 + (q["t1"] - q["t0"]) + float(q.get("freeze", 0))     # 定格结束 = 相当于点中
        self.cx, self.cy = q["p0"]
        self.kiss = "吻" in q["text"]; self.hug = "抱" in q["text"]
        self.up = self.kiss and kiss_up > 0          # 吻：提示挪到两人发际之间，粒子只往上半圈走，不盖脸和吻（11-12 抽帧自查发现爆点糊在两张脸上）
        if self.up:
            self.cy -= kiss_up; self.cx += kiss_dx
        icon = "kiss" if self.kiss else ("hug" if self.hug else "hand")
        self.core = core_layer(icon); self.label = label_layer(label, self.cx, self.cy, self.kind, self.kiss, side)
        self.hold_sec = hold_sec                     # 长按：定格最后 hold_sec 秒＝玩家按住，心形从下往上填满，填满即点中（素材清单「长按」行）
        if self.kind == "hold":
            self.fill, self.fy0, self.fy1 = fill_layer(self.core.width)
        self.p1 = q.get("p1")
        rnd = random.Random(7 + len(label))
        span = (math.pi, 2 * math.pi) if self.up else (0, 2 * math.pi)
        self.orb = [dict(a=span[0] + rnd.random() * (span[1] - span[0]), r=R * (1.9 + rnd.random() * 1.3), s=int(8 + rnd.random() * 14),
                         ph=rnd.random(), gold=(k % 3 == 0)) for k in range(12)]
        rb = random.Random(3)
        ang = (lambda k, n: math.pi * 1.08 + math.pi * 0.84 * k / n) if self.up else (lambda k, n: 2 * math.pi * k / n)
        self.burst = [dict(a=ang(k, 26) + rb.random() * 0.1, f=0.8 + rb.random() * 0.5, s=int(10 + rb.random() * 10),
                           gold=(k % 3 == 0)) for k in range(26)]
        self.pet = [dict(a=ang(k, 14) + rb.random() * 0.15, f=0.8 + rb.random() * 0.4, rot=rb.random() * 180) for k in range(14)]

    def draw(self, F, t, outline):
        if t < self.t0 or t > self.t_end + 0.45:
            return
        cx, cy = self.cx, self.cy
        if t <= self.t_end:                                   # ---- 等待：淡入 + 呼吸 + 环绕小心 ----
            fin = min(1.0, (t - self.t0) / 0.2)
            ph = math.sin(2 * math.pi * (t - self.t0) / 1.2)
            sc, al = 1.0 + 0.08 * ph, (0.9 + 0.1 * ph) * fin
            for o in self.orb:
                life = ((t - self.t0) / 1.6 + o["ph"]) % 1.0
                a = o["a"] + (0 if self.up else 0.15 * (t - self.t0))
                x, y = clampxy(cx + o["r"] * math.cos(a), cy + o["r"] * math.sin(a) - 10 - 18 * life)
                paste_c(F, with_alpha(sprite("heart", o["s"], GOLD if o["gold"] else ROSE), fin * math.sin(math.pi * life) * 0.95), x, y)
            if self.kind == "swipe" and self.p1 and self.p1[1] < cy:   # 上滑（星璃①）：光点从框上沿流向 p1，末端一颗心
                dx, dy = self.p1[0] - cx, self.p1[1] - cy; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
                sx, sy = cx + ux * R * 1.5, cy + uy * R * 1.5; dist = L - R * 1.5; flow = ((t - self.t0) / 1.0) % 1.0
                for k in range(28):
                    u = k / 28; hi = max(0.0, 1 - abs(u - flow) * 6)
                    paste_c(F, with_alpha(sprite("dot", 6, (255, 200, 220)), fin * min(1, 0.35 + 0.6 * (1 - u) + hi)), sx + ux * dist * u, sy + uy * dist * u)
                paste_c(F, with_alpha(sprite("heart", 22), fin), self.p1[0], self.p1[1])
            elif self.kind == "swipe" and self.p1:
                y0 = cy + R * 1.5; dist = self.p1[1] - cy - R; flow = ((t - self.t0) / 1.0) % 1.0
                for k in range(28):
                    u = k / 28; hi = max(0.0, 1 - abs(u - flow) * 6)
                    paste_c(F, with_alpha(sprite("dot", 6, (255, 200, 220)), fin * min(1, 0.35 + 0.6 * (1 - u) + hi)), cx, y0 + dist * u)
                paste_c(F, with_alpha(sprite("heart", 22), fin), cx, y0 + dist + 6)
            if self.kiss:
                for k in range(3):
                    life = ((t - self.t0) / 1.2 + k / 3) % 1.0
                    paste_c(F, with_alpha(sprite("lips", 20 - 3 * k, (255, 110, 150)), fin * math.sin(math.pi * life)),
                            cx + 40 + 70 * life, cy - 10 - 80 * life)
            core = self.core
            if self.kind == "hold":
                hp = min(1.0, max(0.0, (t - (self.t_end - self.hold_sec)) / self.hold_sec))
                if hp > 0:
                    sc, al = 1.0 + 0.04 * hp, 1.0          # 按住时停呼吸、微放大
                    top = self.fy1 - (self.fy1 - self.fy0) * hp
                    m = Image.new("L", self.fill.size, 0); ImageDraw.Draw(m).rectangle([0, int(top), self.fill.width, self.fill.height], fill=255)
                    fl = Image.new("RGBA", self.fill.size, (0, 0, 0, 0)); fl.paste(self.fill, (0, 0), m)
                    core = core.copy(); base = Image.new("RGBA", core.size, (0, 0, 0, 0)); base.alpha_composite(fl); base.alpha_composite(core); core = base
                    th = t - (self.t_end - self.hold_sec)
                    for k in range(int(th * 10)):            # 每秒冒 10 颗小心
                        life = (th - k / 10) / 0.8
                        if 0 <= life <= 1:
                            rx = ((k * 37) % 9 - 4) * 7
                            paste_c(F, with_alpha(sprite("heart", 9 + k % 3 * 3, GOLD if k % 3 == 0 else ROSE), math.sin(math.pi * life)),
                                    cx + rx, cy - R * 1.2 - 60 * life)
            c = core.resize((int(core.width * sc), int(core.height * sc)), Image.LANCZOS)
            paste_c(F, with_alpha(c, al), cx, cy)
            F.alpha_composite(with_alpha(self.label, fin))
        else:                                                 # ---- 点中：0.45s 爆心 + 花瓣 + 描边外扩 ----
            tb = t - self.t_end; p = tb / 0.45; e = 1 - (1 - p) ** 2
            if tb < 0.15:
                c = self.core.resize((int(self.core.width * (1 + 2 * tb)), int(self.core.height * (1 + 2 * tb))), Image.LANCZOS)
                paste_c(F, with_alpha(c, 1 - tb / 0.15), cx, cy)
            if tb < 0.2:
                F.alpha_composite(with_alpha(self.label, 1 - tb / 0.2))
            if tb < 0.3:
                rr = R * (1.2 + 1.4 * tb / 0.3) * 1.2; o = outline.resize((max(2, int(400 * rr / 150)),) * 2, Image.LANCZOS)
                paste_c(F, with_alpha(o, 0.9 * (1 - tb / 0.3)), cx, cy)
            for b in self.burst:
                rr = R * (1.6 + 2.2 * e) * b["f"]; x, y = clampxy(cx + rr * math.cos(b["a"]), cy + rr * math.sin(b["a"]) - 20 * p)
                paste_c(F, with_alpha(sprite("heart", max(6, int(b["s"] * (1.2 - 0.6 * p))), GOLD if b["gold"] else ROSE), 1 - p), x, y)
            for b in self.pet:
                rr = R * (1.4 + 2.6 * e) * b["f"]; x, y = clampxy(cx + rr * math.cos(b["a"]), cy + rr * math.sin(b["a"]) + (0 if self.up else 30 * p))
                paste_c(F, with_alpha(petal(13, b["rot"] + 200 * p), 0.9 * (1 - 0.7 * p)), x, y)
            if self.kiss:
                for k in range(3):
                    paste_c(F, with_alpha(sprite("lips", 22, (255, 110, 150)), 1 - p), cx + (30 + 25 * k) + 90 * e, cy - 20 - (40 + 20 * k) * e)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clean"); ap.add_argument("meta"); ap.add_argument("out")
    ap.add_argument("--speaker", default="艾琳娜")
    ap.add_argument("--labels", default="牵起她的手,褪下长裙,抱住她,吻她")
    ap.add_argument("--kiss-up", type=int, default=0, help="吻的提示往上挪多少像素（720 宽下）；0=照 json 位置")
    ap.add_argument("--kiss-dx", type=int, default=0, help="配合 --kiss-up：吻的提示再横移多少像素（负=左）")
    ap.add_argument("--sides", default="", help="逐个 QTE 的标签位置 below/left/right（照游戏 json hintSide），逗号分隔；空=旧规则")
    ap.add_argument("--hold-sec", type=float, default=1.0, help="长按 QTE 的按住时长（游戏 json holdSec），定格末尾这么久画填充")
    a = ap.parse_args()
    meta = json.load(open(a.meta, encoding="utf-8"))
    labels = a.labels.split(",")
    sides = [x.strip() or None for x in a.sides.split(",")] if a.sides else []
    qs = [Q(q, labels[i] if i < len(labels) else q["text"].split("·")[-1].strip(), a.kiss_up,
            sides[i] if i < len(sides) else None, a.hold_sec, a.kiss_dx) for i, q in enumerate(meta["qte"])]
    extras = [(q["t1"], q.get("_extra", 0.0)) for q in meta["qte"]]
    shift = lambda x: x + sum(e for t1, e in extras if x >= t1 - 1e-6)
    subs = [dict(t0=shift(s["t0"]), t1=shift(s["t1"]), L=sub_layer(s["text"], None if s.get("player") else a.speaker)) for s in meta["subs"]]
    outline = outline_layer()
    total = meta["total"]; n = int(math.ceil(total * FPS))
    tmp = tempfile.mkdtemp(prefix="qteui_")
    try:
        for i in range(n):
            t = i / FPS; F = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            for s in subs:
                if s["t0"] - 0.15 <= t <= s["t1"] + 0.15:
                    F.alpha_composite(with_alpha(s["L"], min(1, (t - s["t0"] + 0.15) / 0.15, (s["t1"] + 0.15 - t) / 0.15)))
            for q in qs:
                q.draw(F, t, outline)
            F.save(os.path.join(tmp, "%05d.png" % i), compress_level=1)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.clean, "-framerate", str(FPS), "-i", os.path.join(tmp, "%05d.png"),
                        "-filter_complex", "[0:v][1:v]overlay=0:0:eof_action=pass,format=yuv420p[v]", "-map", "[v]", "-map", "0:a",
                        "-c:v", "libx264", "-crf", "16", "-r", str(FPS), "-c:a", "copy", "-t", f"{total:.3f}", a.out], check=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("ok", a.out, n, "frames")


if __name__ == "__main__":
    main()
