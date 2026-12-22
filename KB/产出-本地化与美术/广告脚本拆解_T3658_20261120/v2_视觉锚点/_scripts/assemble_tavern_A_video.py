import json
import math
import os
import re
import shutil
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont

OUT_ROOT = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_warm_rescue_study\tavern_A_final"
VID_DIR = os.path.join(OUT_ROOT, "videos")
UI_DIR = os.path.join(OUT_ROOT, "ui_icons")
WORK_DIR = os.path.join(OUT_ROOT, "_assembly")
os.makedirs(WORK_DIR, exist_ok=True)

ENDCARD = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_refs\endcard_4p5s_tavern_legend.mp4"
SFX_DIR = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\v7_barrier_final\audio"

OUT_KB = os.path.join(OUT_ROOT, "X3_温情救美_F40酒馆壁炉_终版_38s.mp4")
OUT_DESK = r"C:\Users\linkang\Desktop\X3_F40_Tavern_WarmRescue_FINAL.mp4"
QC_SHEET = os.path.join(WORK_DIR, "final_qc_tavern_A.jpg")

W, H, FPS = 720, 1280, 30

FONT_SANS_B = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_IMPACT = r"C:\Windows\Fonts\arialbd.ttf"


def get_font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


# Round 4 Director's Cut Timeline (33.90s main + 4.47s endcard = 38.37s total):
# - Big lively facial & body acting on Towel & Fur Cloak
# - Dramatic Iced-Ale Storm-Out marching toward tavern door + 2.6x physical REWIND back into seat!
# - ONE SINGLE UNBROKEN 8.05s CONTINUOUS SHOT from Hot Mulled Wine -> Sip -> Cheek Kiss -> Ear Whisper (ZERO CUTS!)
#
# Cumulative timestamps:
#   t01        : 00.00 - 03.60s  (Rain door knock + Choice 0 [TURN AWAY] / [♥ LET HER IN]!)
#   t02        : 03.60 - 07.20s  (Fireside drenched + ❄️ cloud + Choice 1 -> TOWEL!)
#   t03        : 07.20 - 11.95s  (LIVELY Towel head-rub laugh + BIG +28 burst + Choice 2 -> FUR CLOAK!)
#   t04        : 11.95 - 16.45s  (LIVELY Fur Cloak head-tilt ecstatic laugh + BIG +26 burst!)
#   t05_ask    : 16.45 - 17.75s  (ZERO MUG! "Something hot to drink, please?")
#   t05_hold   : 17.75 - 19.25s  (Living slow-mo expectant smile, ZERO MUG! + Choice 3A -> ICED ALE!)
#   t05_storm  : 19.25 - 22.90s  (Iced mug jaw-drop shock -> STANDS UP & STORMS OUT TOWARD DOOR! + 💢 + FAILED + -16 shake!)
#   t05_rewind : 22.90 - 24.30s  (2.6x REVERSE: zooms backwards from door right back into seat + icy mug zips off! + ⏪ REWIND + TRY AGAIN?!)
#   t05_retry  : 24.30 - 25.85s  (Back cleanly in seat, ZERO MUG! + Choice 3B -> HOT WINE!)
#   t06_08_one : 25.85 - 33.90s  (8.05s ONE-TAKE: Hot Wine sip + BIG +32 burst -> sets cup down -> REAL CHEEK KISS (MAX!) -> Ear Whisper!)
#   + Endcard  : 33.90 - 38.37s  (4.47s TAVERN LEGEND endcard)
TIMELINE = [
    ("t01",        "tav_01.mp4",            0.00, 3.60, 3.60, 1.15, "normal"),
    ("t02",        "tav_02.mp4",            0.00, 3.60, 3.60, 1.15, "normal"),
    ("t03",        "tav_03_lively.mp4",     0.00, 4.20, 4.20, 1.12, "normal"),
    ("t03_hold",   "tav_03_lively.mp4",     4.20, 0.84, 1.60, 1.00, "slowhold"),
    ("t04",        "tav_04_lively.mp4",     0.04, 4.50, 4.50, 1.12, "normal"),
    ("t05_ask",    "tav_05_stormout.mp4",   0.00, 1.15, 1.15, 1.15, "normal"),
    ("t05_hold",   "tav_05_stormout.mp4",   1.15, 0.30, 1.05, 1.00, "slowhold"),
    ("t05_storm",  "tav_05_stormout.mp4",   1.45, 3.50, 3.50, 1.15, "normal"),
    ("t05_rewind", "tav_05_stormout.mp4",   1.15, 3.80, 2.35, 0.62, "rewind"),
    ("t05_retry",  "tav_05_stormout.mp4",   1.15, 0.30, 1.25, 1.00, "slowhold"),
    ("t06_08_one", "tav_06_08_one_take.mp4",0.00, 8.05, 8.05, 1.20, "normal"),
]
MAIN_DUR = round(sum(x[4] for x in TIMELINE), 3)  # 34.85s


def load_ui_icons():
    care = Image.open(os.path.join(UI_DIR, "icons_care_2x2_1.png")).convert("RGBA")
    drinks = Image.open(os.path.join(UI_DIR, "icons_drinks_2x2_1.png")).convert("RGBA")

    def crop_quad(img, qx, qy, pad_frac=0.025):
        iw, ih = img.size
        hw, hh = iw // 2, ih // 2
        px, py = int(hw * pad_frac), int(hh * pad_frac)
        return img.crop((qx * hw + px, qy * hh + py, (qx + 1) * hw - px, (qy + 1) * hh - py))

    bg_rgb = care.getpixel((12, 12))[:3]
    icons = {
        "towel":    crop_quad(care, 0, 0),
        "comb":     crop_quad(care, 1, 0),
        "sponge":   crop_quad(care, 0, 1),
        "cloak":    crop_quad(care, 1, 1),
        "water":    crop_quad(drinks, 0, 0),
        "hot_wine": crop_quad(drinks, 1, 0),
        "iced_ale": crop_quad(drinks, 0, 1),
        "ice_fan":  crop_quad(drinks, 1, 1),
    }
    return icons, bg_rgb


ICONS, ICON_BG_RGB = load_ui_icons()
ICON_CACHE = {}


def get_card_icon(kind, side):
    key = (kind, side)
    if key not in ICON_CACHE:
        ICON_CACHE[key] = ICONS[kind].resize((side, side), Image.Resampling.LANCZOS)
    return ICON_CACHE[key]


def run_cmd(cmd, desc=""):
    print(f">> {desc or cmd[0]}", flush=True)
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode != 0:
        print("CMD FAILED:", " ".join(cmd))
        print("STDERR:", p.stderr[-1500:])
        sys.exit(p.returncode)
    return p


def ffprobe_dur(path):
    p = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", path],
        capture_output=True, text=True,
    )
    return float(p.stdout.strip())


def lerp(a, b, u):
    u = max(0.0, min(1.0, u))
    u = u * u * (3 - 2 * u)
    return a + (b - a) * u


def ease_out_back(u):
    u = max(0.0, min(1.0, u))
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * ((u - 1.0) ** 3) + c1 * ((u - 1.0) ** 2)


def draw_centered_text(draw, text, cx, cy, font, fill):
    bb = draw.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    draw.text((cx - tw / 2 - bb[0], cy - th / 2 - bb[1]), text, font=font, fill=fill)


def draw_star(draw, cx, cy, r_out, fill):
    r_in = r_out * 0.34
    pts = []
    for i in range(8):
        a = math.radians(i * 45)
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    draw.polygon(pts, fill=fill)


def draw_heart(draw, cx, cy, r, fill=(226, 36, 62, 255), outline=(255, 224, 152, 255), broken=False, glossy=True):
    pts = []
    for deg in range(0, 360, 8):
        a = math.radians(deg)
        x = 16 * (math.sin(a) ** 3)
        y = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        pts.append((cx + x * r / 17.0, cy + y * r / 17.0))
    draw.polygon(pts, fill=fill, outline=outline)
    if glossy and not broken and r >= 10:
        hx, hy = cx - r * 0.36, cy - r * 0.24
        hr = max(2, r * 0.16)
        draw.ellipse([hx - hr, hy - hr * 0.8, hx + hr, hy + hr * 0.8], fill=(255, 206, 214, 255))
    if broken:
        crack = [
            (cx + 1, cy - r * 0.52),
            (cx - r * 0.16, cy - r * 0.08),
            (cx + r * 0.16, cy + r * 0.14),
            (cx - r * 0.08, cy + r * 0.72),
        ]
        draw.line(crack, fill=(32, 10, 14, 255), width=max(2, int(r * 0.14)))


# Affection celebration timings synced to Round 4.4 (FAIL drains affection to 0% empty, REWIND restores 0% -> 72%!)
AFFECTION_EVENTS = [
    (7.45,  1.65, "+28",  (255, 226, 178), False, False),
    (13.30, 1.65, "+26",  (255, 226, 178), False, False),
    (21.20, 1.95, "-72",  (255, 108, 108), True,  False),
    (27.05, 1.80, "+32",  (255, 232, 138), False, False),
    (31.70, 3.05, "MAX!", (255, 234, 118), False, True),
]


def affection_value(t):
    if t < 3.60:
        return 0.0
    if t < 7.45:
        return lerp(14.0, 18.0, (t - 3.60) / 3.85)
    if t < 7.95:
        return lerp(18.0, 46.0, (t - 7.45) / 0.50)
    if t < 13.30:
        return 46.0
    if t < 13.80:
        return lerp(46.0, 72.0, (t - 13.30) / 0.50)
    if t < 21.20:
        return 72.0
    if t < 21.75:
        return lerp(72.0, 0.0, (t - 21.20) / 0.55)
    if t < 23.20:
        return 0.0
    if t < 25.55:
        return lerp(0.0, 72.0, (t - 23.20) / 2.35)
    if t < 27.05:
        return 72.0
    if t < 27.55:
        return lerp(72.0, 90.0, (t - 27.05) / 0.50)
    if t < 31.70:
        return 90.0
    return lerp(90.0, 100.0, (t - 31.70) / 0.50)


def draw_heart_particle_burst(im, t, t0, count=9, spread_max=False):
    dt = t - t0
    dur = 1.65 if not spread_max else 2.60
    if dt < 0 or dt > dur:
        return
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    seeds = [
        (180, 420, -45, -240, 14, 0.00),
        (540, 390,  55, -260, 16, 0.05),
        (135, 290, -25, -210, 13, 0.10),
        (585, 310,  35, -220, 15, 0.08),
        (260, 260, -65, -230, 12, 0.14),
        (470, 250,  45, -240, 14, 0.12),
        (110, 190, -15, -140, 11, 0.04),
        (330, 180,  20, -160, 12, 0.16),
        (610, 460,  30, -270, 15, 0.06),
        (160, 540, -35, -290, 14, 0.18),
        (520, 520,  40, -280, 16, 0.20),
        (360, 340,   0, -250, 15, 0.09),
        (220, 480, -50, -270, 13, 0.15),
        (490, 440,  45, -260, 15, 0.11),
    ]
    for i, (sx, sy, vx, vy, base_r, delay) in enumerate(seeds[:count]):
        pu = (dt - delay) / (dur - delay)
        if pu <= 0 or pu >= 1.0:
            continue
        alpha = int(255 * min(1.0, pu / 0.15) * max(0.0, (1.0 - pu) / 0.35))
        if alpha <= 8:
            continue
        wobble = math.sin(pu * math.pi * 3.5 + i) * 18
        px = sx + vx * pu + wobble
        py = sy + vy * (pu ** 0.85)
        scale = 0.6 + 0.65 * math.sin(min(1.0, pu * 2.2) * math.pi * 0.5)
        if i % 3 == 2:
            draw_star(d, px, py, base_r * 0.95 * scale, (255, 228, 128, alpha))
        else:
            col = (242, 54, 92, alpha) if i % 2 == 0 else (255, 118, 146, alpha)
            draw_heart(d, px, py, base_r * scale, fill=col, outline=(255, 228, 168, alpha), glossy=True)
    im.alpha_composite(layer)


def draw_t3978_affection_bar(im, t, val, is_fail_dip):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    active_ev = None
    for ev in AFFECTION_EVENTS:
        if ev[0] <= t <= ev[0] + ev[1]:
            active_ev = ev
            break

    shake_x = 0
    heart_scale = 1.0
    ring_u = -1.0
    sweep_u = -1.0
    if active_ev is not None:
        t0, dur, lbl, col, is_fail, is_max = active_ev
        dt = t - t0
        if is_fail:
            if dt < 0.60:
                shake_x = int(math.sin(dt * 44.0) * 10 * (1.0 - dt / 0.60))
                ring_u = dt / 0.60
        else:
            if dt < 0.55:
                p = dt / 0.55
                heart_scale = 1.0 + 0.56 * math.sin(p * math.pi) * (1.0 - 0.3 * p)
            elif is_max:
                heart_scale = 1.0 + 0.14 * abs(math.sin(dt * 6.5))
            if dt < 0.65:
                ring_u = dt / 0.65
            if dt < 0.60:
                sweep_u = dt / 0.60

    cy = 68
    tx0, ty0, tx1, ty1 = 74 + shake_x, cy - 23, 394 + shake_x, cy + 23

    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([tx0 + 3, ty0 + 5, tx1 + 3, ty1 + 5], radius=23, fill=(10, 4, 2, 155))
    im.alpha_composite(sh)

    border_col = (255, 128, 118, 255) if is_fail_dip else (252, 214, 126, 255)
    d.rounded_rectangle([tx0, ty0, tx1, ty1], radius=23, fill=(68, 26, 28, 252), outline=(42, 18, 8, 255), width=6)
    d.rounded_rectangle([tx0 + 3, ty0 + 3, tx1 - 3, ty1 - 3], radius=20, fill=(40, 14, 18, 255), outline=border_col, width=4)

    fx0, fy0, fx1, fy1 = tx0 + 9, ty0 + 8, tx1 - 9, ty1 - 8
    max_w = fx1 - fx0
    fw = int(max_w * max(0.0, min(1.0, val / 100.0)))
    if val >= 99.5:
        bar_main = (242, 184, 58, 255)
        bar_hi = (255, 232, 146, 255)
    elif is_fail_dip:
        bar_main = (182, 40, 52, 255)
        bar_hi = (224, 96, 106, 255)
    else:
        bar_main = (232, 42, 80, 255)
        bar_hi = (255, 134, 158, 255)

    if fw >= 6:
        fw_draw = max(18, fw)
        d.rounded_rectangle([fx0, fy0, fx0 + fw_draw, fy1], radius=14, fill=bar_main)
        if fw_draw > 26:
            d.rounded_rectangle([fx0 + 5, fy0 + 3, fx0 + fw_draw - 5, fy0 + 11], radius=4, fill=bar_hi)
    else:
        fw_draw = 0

    if 0.0 <= sweep_u <= 1.0 and fw_draw > 32:
        sx = int(lerp(fx0 + 5, fx0 + fw_draw - 34, sweep_u))
        d.rounded_rectangle([sx, fy0 + 1, min(fx0 + fw_draw - 2, sx + 36), fy1 - 1], radius=8, fill=(255, 250, 218, 255))

    hx, hy = 68 + shake_x, cy + 1
    if 0.0 <= ring_u <= 1.0:
        rr = int(lerp(32, 88, ring_u))
        ra = int(240 * (1.0 - ring_u))
        ring_col = (255, 92, 92, ra) if is_fail_dip else (255, 224, 128, ra)
        d.ellipse([hx - rr, hy - rr, hx + rr, hy + rr], outline=ring_col, width=max(2, int(7 * (1.0 - ring_u))))
        if not is_fail_dip:
            for k in range(6):
                ang = math.radians(k * 60 + 20)
                sr = lerp(34, 82, ring_u)
                draw_star(d, hx + math.cos(ang) * sr, hy + math.sin(ang) * sr, 10 * (1.0 - ring_u * 0.5), (255, 238, 156, ra))

    draw_heart(
        d, hx, hy, 34 * heart_scale,
        fill=(232, 34, 64, 255) if not is_fail_dip else (168, 34, 46, 255),
        outline=(255, 230, 162, 255),
        broken=is_fail_dip,
        glossy=True,
    )

    if active_ev is not None:
        t0, dur, ptxt, pcol, is_fail, is_max = active_ev
        u = (t - t0) / dur
        pop = ease_out_back(min(1.0, (t - t0) / 0.28))
        dy = int(lerp(12, -12, u))
        pa = int(255 * min(1.0, u / 0.10) * max(0.0, (1.0 - u) / 0.25))
        if pa > 10:
            f_sz = max(22, int(30 * min(1.26, pop)))
            f_pop = get_font(FONT_SANS_B, f_sz)
            dl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            dd = ImageDraw.Draw(dl)
            bb = dd.textbbox((0, 0), ptxt, font=f_pop)
            pw = (bb[2] - bb[0]) + 34
            ph = max(44, (bb[3] - bb[1]) + 18)
            px0 = tx1 + 14
            py0 = cy - ph // 2 + dy
            bg_c = (138, 22, 28, int(pa * 0.94)) if is_fail else ((192, 126, 20, int(pa * 0.95)) if is_max else (58, 24, 22, int(pa * 0.92)))
            bd_c = (255, 134, 124, pa) if is_fail else (255, 226, 128, pa)
            dd.rounded_rectangle([px0, py0, px0 + pw, py0 + ph], radius=ph // 2, fill=bg_c, outline=bd_c, width=3)
            draw_centered_text(dd, ptxt, px0 + pw / 2, py0 + ph / 2, f_pop, (pcol[0], pcol[1], pcol[2], pa))
            im.alpha_composite(dl)

    im.alpha_composite(layer)


def draw_thought_cloud(im, cx, cy, kind, alpha=255, scale=1.0):
    if alpha <= 8 or scale <= 0.1:
        return
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    fill_col = (255, 250, 238, alpha)
    rim_col = (192, 148, 82, alpha)
    s = scale

    for dx, dy, rr in [(-46, 42, 6), (-32, 29, 10)]:
        d.ellipse([cx + dx * s - rr * s, cy + dy * s - rr * s, cx + dx * s + rr * s, cy + dy * s + rr * s], fill=fill_col, outline=rim_col, width=2)

    lobes = [(-28, 2, 24), (28, 2, 24), (-14, -14, 25), (14, -14, 25), (0, 12, 24), (0, -2, 28)]
    for lx, ly, lr in lobes:
        d.ellipse([cx + lx * s - (lr + 2) * s, cy + ly * s - (lr + 2) * s, cx + lx * s + (lr + 2) * s, cy + ly * s + (lr + 2) * s], fill=rim_col)
    for lx, ly, lr in lobes:
        d.ellipse([cx + lx * s - lr * s, cy + ly * s - lr * s, cx + lx * s + lr * s, cy + ly * s + lr * s], fill=fill_col)

    if kind == "cold":
        col = (44, 152, 226, alpha)
        for deg in range(0, 180, 60):
            a = math.radians(deg)
            dx, dy = math.cos(a) * 20 * s, math.sin(a) * 20 * s
            d.line([(cx - dx, cy - dy), (cx + dx, cy + dy)], fill=col, width=3)
            for sgn in (-1, 1):
                bx, by = cx + sgn * dx * 0.62, cy + sgn * dy * 0.62
                for off in (-42, 42):
                    ba = math.radians(deg + off)
                    d.line([(bx, by), (bx + sgn * math.cos(ba) * 7 * s, by + sgn * math.sin(ba) * 7 * s)], fill=col, width=2)
    elif kind == "warm":
        draw_heart(d, cx - 9 * s, cy + 4 * s, 15 * s, fill=(228, 44, 82, alpha), outline=(156, 24, 48, alpha), glossy=True)
        draw_heart(d, cx + 15 * s, cy - 8 * s, 11 * s, fill=(244, 96, 126, alpha), outline=(168, 38, 62, alpha), glossy=True)

    im.alpha_composite(layer)


def draw_anger_vein(im, cx, cy, alpha=255):
    if alpha <= 8:
        return
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    col = (232, 48, 48, alpha)
    out = (255, 232, 220, alpha)
    for sx, sy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
        pts = [(cx + sx * 18, cy + sy * 5), (cx + sx * 7, cy + sy * 7), (cx + sx * 5, cy + sy * 18)]
        d.line(pts, fill=out, width=8, joint="curve")
        d.line(pts, fill=col, width=4, joint="curve")
    im.alpha_composite(layer)


def draw_speech_bubble(im, lines, cx, cy, font, alpha=255, urgent=False, tail_up=False):
    if alpha <= 8:
        return
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    line_sizes = [d.textbbox((0, 0), ln, font=font) for ln in lines]
    max_tw = max(b[2] - b[0] for b in line_sizes)
    line_h = max(b[3] - b[1] for b in line_sizes)
    gap = 7
    total_th = line_h * len(lines) + gap * (len(lines) - 1)

    pad_x, pad_y = 26, 16
    bw, bh = int(max_tw + pad_x * 2), int(total_th + pad_y * 2)
    x0 = int(cx - bw / 2)
    y0 = int(cy - bh / 2)
    x1 = x0 + bw
    y1 = y0 + bh

    if x0 < 22:
        shift = 22 - x0
        x0 += shift
        x1 += shift
    if x1 > W - 22:
        shift = x1 - (W - 22)
        x0 -= shift
        x1 -= shift

    bg_fill = (255, 240, 232, alpha) if urgent else (255, 250, 240, alpha)
    rim_col = (212, 58, 52, alpha) if urgent else (188, 144, 76, alpha)
    txt_col = (156, 24, 24, alpha) if urgent else (56, 30, 14, alpha)

    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([x0 + 3, y0 + 5, x1 + 3, y1 + 5], radius=24, fill=(14, 8, 4, int(alpha * 0.38)))
    im.alpha_composite(sh)

    if tail_up:
        tx = x0 + int(bw * 0.68)
        tail = [(tx - 10, y0 + 3), (tx + 12, y0 + 3), (tx + 24, y0 - 24)]
        d.polygon(tail, fill=bg_fill, outline=rim_col)
        d.rounded_rectangle([x0, y0, x1, y1], radius=24, fill=bg_fill, outline=rim_col, width=3)
        d.line([(tx - 8, y0 + 1), (tx + 10, y0 + 1)], fill=bg_fill, width=5)
    else:
        tx = x0 + int(bw * 0.30)
        tail = [(tx - 8, y1 - 3), (tx + 14, y1 - 3), (tx - 18, y1 + 22)]
        d.polygon(tail, fill=bg_fill, outline=rim_col)
        d.rounded_rectangle([x0, y0, x1, y1], radius=24, fill=bg_fill, outline=rim_col, width=3)
        d.line([(tx - 6, y1 - 1), (tx + 12, y1 - 1)], fill=bg_fill, width=5)

    start_y = y0 + (bh - total_th) / 2
    for i, ln in enumerate(lines):
        draw_centered_text(d, ln, (x0 + x1) / 2, start_y + i * (line_h + gap) + line_h / 2, font, txt_col)

    im.alpha_composite(layer)


def draw_door_choice_buttons(im, t, f_btn):
    clicked = t >= 3.05
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    y0, y1 = 1096, 1168
    bw = 286
    gap = 32
    x_l = (W - (bw * 2 + gap)) // 2
    x_r = x_l + bw + gap

    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([x_l + 3, y0 + 5, x_l + bw + 3, y1 + 5], radius=18, fill=(0, 0, 0, 145))
    sd.rounded_rectangle([x_r + 3, y0 + 5, x_r + bw + 3, y1 + 5], radius=18, fill=(0, 0, 0, 145))
    im.alpha_composite(sh)

    d.rounded_rectangle([x_l, y0, x_l + bw, y1], radius=18, fill=(46, 48, 54, 238), outline=(154, 158, 168, 255), width=3)
    draw_centered_text(d, "TURN AWAY", x_l + bw / 2, (y0 + y1) / 2, f_btn, (226, 228, 234, 255))

    r_fill = (52, 198, 102, 255) if clicked else (36, 164, 82, 248)
    r_rim = (255, 246, 178, 255) if clicked else (186, 248, 196, 255)
    d.rounded_rectangle([x_r, y0, x_r + bw, y1], radius=18, fill=r_fill, outline=r_rim, width=4 if clicked else 3)
    draw_heart(d, x_r + 44, (y0 + y1) / 2 + 1, 14, fill=(255, 255, 255, 255), outline=(228, 62, 84, 255), glossy=False)
    draw_centered_text(d, "LET HER IN", x_r + bw / 2 + 14, (y0 + y1) / 2, f_btn, (255, 255, 255, 255))

    im.alpha_composite(layer)

    if t >= 2.40:
        u = (t - 2.40) / 0.65
        draw_cursor(im, lerp(W / 2 - 40, x_r + bw / 2 + 16, u), lerp(1248, (y0 + y1) / 2 + 6, u), clicking=(3.05 <= t <= 3.55))


def draw_floating_item_card(im, box, icon_kind, label, font, active=False, clicked=False, wrong=False, disabled=False):
    x0, y0, x1, y1 = box
    cw, ch = x1 - x0, y1 - y0
    radius = 18

    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([x0 + 3, y0 + 6, x1 + 3, y1 + 6], radius=radius, fill=(14, 8, 4, 138))
    im.alpha_composite(sh)

    card = Image.new("RGBA", (cw, ch), ICON_BG_RGB + (255,))
    cd = ImageDraw.Draw(card)

    icon_area_h = ch - 44
    side = min(cw - 14, icon_area_h - 6)
    ic = get_card_icon(icon_kind, side)
    ox = (cw - side) // 2
    oy = 6 + (icon_area_h - 6 - side) // 2
    card.alpha_composite(ic, (ox, oy))

    if wrong:
        border_col = (232, 54, 54, 255)
        bw = 5
        cd.rectangle([0, ch - 42, cw, ch], fill=(198, 42, 46, 255))
        txt_col = (255, 246, 238, 255)
    elif clicked:
        border_col = (242, 186, 56, 255)
        bw = 5
        cd.rectangle([0, ch - 42, cw, ch], fill=(232, 178, 56, 255))
        txt_col = (44, 22, 6, 255)
    elif active:
        border_col = (236, 188, 86, 255)
        bw = 4
        txt_col = (48, 26, 12, 255)
    else:
        border_col = (202, 158, 84, 255)
        bw = 3
        txt_col = (56, 34, 18, 255)

    draw_centered_text(cd, label, cw / 2, ch - 21, font, txt_col)

    if disabled:
        veil = Image.new("RGBA", (cw, ch), (34, 16, 16, 125))
        card.alpha_composite(veil)
        cd = ImageDraw.Draw(card)
        cx, cy = cw // 2, icon_area_h // 2 + 4
        cd.line([(cx - 26, cy - 26), (cx + 26, cy + 26)], fill=(238, 66, 66, 245), width=7)
        cd.line([(cx + 26, cy - 26), (cx - 26, cy + 26)], fill=(238, 66, 66, 245), width=7)
    elif wrong:
        bx, by = cw - 22, 22
        cd.ellipse([bx - 15, by - 15, bx + 15, by + 15], fill=(216, 40, 46, 255), outline=(255, 240, 230, 255), width=2)
        cd.line([(bx - 6, by - 6), (bx + 6, by + 6)], fill=(255, 255, 255, 255), width=3)
        cd.line([(bx + 6, by - 6), (bx - 6, by + 6)], fill=(255, 255, 255, 255), width=3)
    elif clicked:
        bx, by = cw - 22, 22
        cd.ellipse([bx - 15, by - 15, bx + 15, by + 15], fill=(42, 170, 86, 255), outline=(255, 252, 232, 255), width=2)
        cd.line([(bx - 6, by), (bx - 1, by + 6), (bx + 7, by - 5)], fill=(255, 255, 255, 255), width=3)

    mask = Image.new("L", (cw, ch), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([0, 0, cw - 1, ch - 1], radius=radius, fill=255)
    card.putalpha(mask)

    rim = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rim)
    rd.rounded_rectangle([1, 1, cw - 2, ch - 2], radius=radius, outline=border_col, width=bw)
    card.alpha_composite(rim)

    im.alpha_composite(card, (x0, y0))


def draw_ribbon_banner(im, u, title, f_title, with_broken_heart=True):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    a = int(255 * u)
    cy = int(lerp(945, 910, u))
    x0, x1 = 128, W - 128
    y0, y1 = cy - 48, cy + 48

    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([x0 + 4, y0 + 7, x1 + 4, y1 + 7], radius=14, fill=(12, 4, 4, int(145 * u)))
    im.alpha_composite(sh)

    d.polygon([(x0 - 52, cy - 36), (x0 + 8, cy - 36), (x0 + 8, cy + 36), (x0 - 52, cy + 36), (x0 - 30, cy)],
              fill=(116, 16, 26, a), outline=(242, 198, 102, a))
    d.polygon([(x1 + 52, cy - 36), (x1 - 8, cy - 36), (x1 - 8, cy + 36), (x1 + 52, cy + 36), (x1 + 30, cy)],
              fill=(116, 16, 26, a), outline=(242, 198, 102, a))

    d.rounded_rectangle([x0, y0, x1, y1], radius=14, fill=(138, 18, 30, a), outline=(248, 206, 112, a), width=4)
    d.rounded_rectangle([x0 + 6, y0 + 6, x1 - 6, y1 - 6], radius=10, outline=(218, 148, 72, int(200 * u)), width=1)

    if with_broken_heart:
        draw_heart(d, x0 + 66, cy + 2, 26, fill=(232, 38, 66, a), outline=(255, 224, 154, a), broken=True, glossy=False)
        draw_centered_text(d, title, (x0 + 108 + x1 - 18) / 2, cy, f_title, (255, 246, 232, a))
    else:
        draw_centered_text(d, title, (x0 + x1) / 2, cy, f_title, (255, 246, 232, a))

    im.alpha_composite(layer)


def draw_rewind_fx(im, t, t0, dur, f_sm):
    """Crisp VHS rewind scanlines + flash edge + pulsing crimson ⏪ REWIND circular badge!"""
    dt = t - t0
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    # Brief white-gold flash right as rewind kicks in (0.00 - 0.16s) and finishes (last 0.14s)
    if dt < 0.16:
        fa = int(145 * (1.0 - dt / 0.16))
        d.rectangle([0, 0, W, H], fill=(255, 244, 224, fa))
    elif dt > dur - 0.14:
        fa = int(125 * ((dt - (dur - 0.14)) / 0.14))
        d.rectangle([0, 0, W, H], fill=(255, 244, 224, fa))

    # Subtle animated horizontal VHS rewind tracking streaks
    for k in range(4):
        sy = int(((t * 620 + k * 310) % H))
        d.rectangle([0, sy, W, sy + 4], fill=(255, 242, 215, 55))

    # Pulsing ⏪ REWIND crimson circle badge beside enlarged top bar
    cx, cy = 456, 72
    rr = int(44 * (1.0 + 0.08 * math.sin(t * 26.0)))
    d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(142, 20, 28, 245), outline=(252, 212, 122, 255), width=3)
    d.polygon([(cx - 18, cy - 8), (cx - 2, cy - 18), (cx - 2, cy + 2)], fill=(255, 248, 236, 255))
    d.polygon([(cx + 1, cy - 8), (cx + 17, cy - 18), (cx + 17, cy + 2)], fill=(255, 248, 236, 255))
    draw_centered_text(d, "REWIND", cx, cy + 16, f_sm, (255, 234, 186, 255))
    im.alpha_composite(layer)


def draw_cursor(im, cx, cy, clicking=False):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    if clicking:
        d.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], outline=(255, 224, 120, 240), width=4)
        d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=(255, 224, 120, 120))
    pts = [
        (cx, cy), (cx, cy + 38), (cx + 11, cy + 28),
        (cx + 19, cy + 42), (cx + 26, cy + 39), (cx + 17, cy + 25), (cx + 30, cy + 25),
    ]
    d.polygon([(x + 3, y + 3) for x, y in pts], fill=(0, 0, 0, 140))
    d.polygon(pts, fill=(255, 252, 244, 255), outline=(28, 20, 12, 255))
    im.alpha_composite(layer)


def render_overlay_frame(t):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    f_card_lbl = get_font(FONT_SANS_B, 19)
    f_bubble = get_font(FONT_SANS_B, 23)
    f_btn = get_font(FONT_SANS_B, 22)
    f_fail = get_font(FONT_IMPACT, 46)
    f_rew = get_font(FONT_SANS_B, 13)

    # 0) BEAT 0 OPENING DOOR CHOICE (1.65 - 3.56s: [TURN AWAY] vs [♥ LET HER IN]!)
    if 1.65 <= t < 3.56:
        draw_door_choice_buttons(im, t, f_btn)

    # 1) TOP-LEFT COMPACT HEART + BAR WITH HIGH-IMPACT POP / SWEEP / SHAKE (starts at 3.60s)
    if t >= 3.60:
        val = affection_value(t)
        is_fail_dip = (21.20 <= t <= 23.20)
        draw_t3978_affection_bar(im, t, val, is_fail_dip)

    # 2) RISING HEART & SPARKLE PARTICLE BURSTS ON EVERY AFFECTION SURGE!
    draw_heart_particle_burst(im, t, 7.45,  count=9,  spread_max=False)
    draw_heart_particle_burst(im, t, 13.30, count=9,  spread_max=False)
    draw_heart_particle_burst(im, t, 27.05, count=11, spread_max=False)
    draw_heart_particle_burst(im, t, 31.70, count=14, spread_max=True)

    # 3) UPPER-RIGHT SPRING-POP THOUGHT CLOUDS (❄️ / 💕) & ANGER MARK (💢)
    for c0, c1, ckind in [
        (3.85,  4.78,  "cold"),
        (7.50,  10.15, "warm"),
        (13.35, 16.85, "warm"),
        (27.10, 30.15, "warm"),
    ]:
        if c0 <= t <= c1:
            sc = ease_out_back(min(1.0, (t - c0) / 0.28))
            al = int(255 * min(1.0, (t - c0) / 0.14, (c1 - t) / 0.22))
            draw_thought_cloud(im, 594, 166, ckind, alpha=max(0, al), scale=sc)

    if 20.25 <= t <= 23.15:
        u = min(1.0, (t - 20.25) / 0.16, (23.15 - t) / 0.18)
        draw_anger_vein(im, 148, 228, int(255 * max(0.0, u)))

    # 4) PRE-CHOICE SPEECH BUBBLES + SIGNATURE CHEEK-KISS EAR-WHISPER BUBBLE!
    bubbles = [
        (4.80,  7.15,  ["I'm soaking wet!"],                               545, 152, False, False),
        (10.65, 12.96, ["Still so cold..."],                               548, 152, False, False),
        (17.60, 19.65, ["Something hot,", "please?"],                      548, 156, False, False),
        (25.57, 26.76, ["Something HOT,", "please!"],                      548, 156, True,  False),
        (32.05, 34.75, ["Forget the guest room...", "take me to yours."],  345, 925, False, True),
    ]
    for b0, b1, blines, bx, by, burg, tup in bubbles:
        if b0 <= t <= b1:
            u = min(1.0, (t - b0) / 0.18, (b1 - t) / 0.18)
            draw_speech_bubble(im, blines, bx, by, f_bubble, alpha=int(255 * max(0.0, u)), urgent=burg, tail_up=tup)

    # 5) FLOATING MODERN-CLEAR ITEM CARDS (STRICT ZERO-SPOILER + ZERO-HITCH TIMING!)
    cy0, cy1 = 1024, 1228
    bw3, g3 = 206, 17
    x3_0 = (W - (bw3 * 3 + g3 * 2)) // 2

    # Beat 1 (4.80 - 7.18s): STRICTLY BEFORE t03 towel enters at 7.20s!
    if 4.80 <= t < 7.18:
        clicked = t >= 6.75
        draw_floating_item_card(im, (x3_0, cy0, x3_0 + bw3, cy1), "towel",  "TOWEL",  f_card_lbl, active=True, clicked=clicked)
        draw_floating_item_card(im, (x3_0 + bw3 + g3, cy0, x3_0 + 2 * bw3 + g3, cy1), "comb",   "COMB",   f_card_lbl)
        draw_floating_item_card(im, (x3_0 + 2 * (bw3 + g3), cy0, x3_0 + 3 * bw3 + 2 * g3, cy1), "sponge", "SPONGE", f_card_lbl)
        if t >= 6.05:
            u = (t - 6.05) / 0.70
            draw_cursor(im, lerp(W / 2 + 85, x3_0 + bw3 / 2 + 12, u), lerp(1260, 1132, u), clicking=(6.75 <= t <= 7.15))

    # Beat 2 (10.65 - 12.98s, monotonic seamless glide into t04 at 13.00s!)
    elif 10.65 <= t < 12.98:
        clicked = t >= 12.40
        bw2, g2 = 236, 36
        x2_0 = (W - (bw2 * 2 + g2)) // 2
        draw_floating_item_card(im, (x2_0, cy0, x2_0 + bw2, cy1), "cloak",   "FUR CLOAK", f_card_lbl, active=True, clicked=clicked)
        draw_floating_item_card(im, (x2_0 + bw2 + g2, cy0, x2_0 + 2 * bw2 + g2, cy1), "ice_fan", "ICE FAN",   f_card_lbl)
        if t >= 11.70:
            u = (t - 11.70) / 0.70
            draw_cursor(im, lerp(W / 2 + 100, x2_0 + bw2 / 2 + 14, u), lerp(1260, 1132, u), clicking=(12.40 <= t <= 12.96))

    # Beat 3A (17.65 - 19.68s): STRICTLY BEFORE frosted mug enters at 19.70s!
    elif 17.65 <= t < 19.68:
        clicked = t >= 19.25
        draw_floating_item_card(im, (x3_0, cy0, x3_0 + bw3, cy1), "water",    "WATER",    f_card_lbl)
        draw_floating_item_card(im, (x3_0 + bw3 + g3, cy0, x3_0 + 2 * bw3 + g3, cy1), "hot_wine", "HOT WINE", f_card_lbl)
        draw_floating_item_card(im, (x3_0 + 2 * (bw3 + g3), cy0, x3_0 + 3 * bw3 + 2 * g3, cy1), "iced_ale", "ICED ALE", f_card_lbl, active=True, wrong=clicked)
        if t >= 18.55:
            u = (t - 18.55) / 0.70
            draw_cursor(im, lerp(W / 2 - 40, x3_0 + 2.5 * bw3 + 2 * g3 + 8, u), lerp(1260, 1132, u), clicking=(19.25 <= t <= 19.66))

    # Center-Lower FAILED Ribbon while she stands up & storms out toward tavern door! (21.20 - 23.18s)
    elif 21.20 <= t < 23.18:
        u = min(1.0, (t - 21.20) / 0.16)
        draw_ribbon_banner(im, u, "FAILED", f_fail, with_broken_heart=True)

    # Silky 2.35s Door-to-Seat ⏪ REWIND + TRY AGAIN? (23.20 - 25.53s)
    elif 23.20 <= t < 25.53:
        u = min(1.0, (t - 23.20) / 0.16)
        draw_rewind_fx(im, t, 23.20, 2.35, f_rew)
        draw_ribbon_banner(im, u, "TRY AGAIN?", f_fail, with_broken_heart=False)

    # Beat 3B (25.57 - 26.78s): STRICTLY BEFORE steaming hot wine one-take starts at 26.80s!
    elif 25.57 <= t < 26.78:
        clicked = t >= 26.35
        draw_floating_item_card(im, (x3_0, cy0, x3_0 + bw3, cy1), "water",    "WATER",    f_card_lbl)
        draw_floating_item_card(im, (x3_0 + bw3 + g3, cy0, x3_0 + 2 * bw3 + g3, cy1), "hot_wine", "HOT WINE", f_card_lbl, active=True, clicked=clicked)
        draw_floating_item_card(im, (x3_0 + 2 * (bw3 + g3), cy0, x3_0 + 3 * bw3 + 2 * g3, cy1), "iced_ale", "ICED ALE", f_card_lbl, disabled=True)
        if t >= 25.80:
            u = (t - 25.80) / 0.55
            draw_cursor(im, lerp(W - 110, x3_0 + 1.5 * bw3 + g3 + 10, u), lerp(1258, 1132, u), clicking=(26.35 <= t <= 26.76))

    return im


def build_base_av():
    seg_files = []
    for key, fn, src_start, src_dur, out_dur, vol, mode in TIMELINE:
        src = os.path.join(VID_DIR, fn)
        if not os.path.exists(src):
            raise FileNotFoundError(f"Missing clip: {src}")
        out_seg = os.path.join(WORK_DIR, f"seg_r43_{key}.mp4")
        if os.path.exists(out_seg) and abs(ffprobe_dur(out_seg) - out_dur) < 0.08:
            print(f">> Reuse cached segment {key} ({out_dur:.2f}s)", flush=True)
            seg_files.append(out_seg)
            continue
        if mode == "normal":
            vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},format=yuv420p"
            af = (
                f"aresample=48000,aformat=channel_layouts=stereo,"
                f"volume={vol:.2f},"
                f"afade=t=in:st=0:d=0.04,afade=t=out:st={max(0.08, out_dur - 0.05):.3f}:d=0.05"
            )
            run_cmd(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-ss", f"{src_start:.3f}", "-i", src, "-t", f"{out_dur:.3f}",
                    "-vf", vf, "-af", af,
                    "-c:v", "libx264", "-crf", "16", "-preset", "fast",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                    out_seg,
                ],
                f"Normalize AV {key} ({fn} [{src_start:.2f}+{out_dur:.2f}s])",
            )
        elif mode == "rewind":
            # Silky 1.61x optical-flow 30fps physical rewind from tavern door straight back into seat (2.30s)!
            speed = src_dur / out_dur
            vf = (
                f"trim=start={src_start:.3f}:duration={src_dur:.3f},setpts=PTS-STARTPTS,"
                f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                f"reverse,setpts=(PTS-STARTPTS)/{speed:.4f},"
                f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,"
                f"format=yuv420p"
            )
            at1 = min(2.0, speed)
            at2 = max(0.5, speed / at1)
            af = (
                f"atrim=start={src_start:.3f}:duration={src_dur:.3f},asetpts=PTS-STARTPTS,"
                f"areverse,atempo={at1:.4f},atempo={at2:.4f},aresample=48000,aformat=channel_layouts=stereo,volume={vol:.2f},"
                f"afade=t=in:st=0:d=0.05,afade=t=out:st={max(0.08, out_dur - 0.06):.3f}:d=0.06"
            )
            run_cmd(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-i", src,
                    "-vf", vf, "-af", af,
                    "-t", f"{out_dur:.3f}",
                    "-c:v", "libx264", "-crf", "16", "-preset", "fast",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                    out_seg,
                ],
                f"Build silky {speed:.2f}x 30fps MCI Door-to-Seat REWIND {key} ({src_dur:.2f}s -> {out_dur:.2f}s)",
            )
        else:
            # Silky optical-flow 30fps gentle slow-mo (~1.9x from 17 real frames — ZERO 4fps slideshow stutter!)
            pts_mult = out_dur / src_dur
            vf = (
                f"trim=start={src_start:.3f}:duration={src_dur:.3f},setpts=(PTS-STARTPTS)*{pts_mult:.4f},"
                f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,"
                f"format=yuv420p"
            )
            af = (
                f"highpass=f=120,lowpass=f=1400,volume=0.022,"
                f"afade=t=in:st=0:d=0.10,afade=t=out:st={max(0.1, out_dur - 0.12):.3f}:d=0.12"
            )
            run_cmd(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-i", src,
                    "-f", "lavfi", "-i", f"anoisesrc=c=brown:r=48000:a=0.5:d={out_dur:.3f}",
                    "-filter_complex", f"[0:v]{vf}[v];[1:a]{af},aformat=channel_layouts=stereo[a]",
                    "-map", "[v]", "-map", "[a]",
                    "-t", f"{out_dur:.3f}",
                    "-c:v", "libx264", "-crf", "16", "-preset", "fast",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                    out_seg,
                ],
                f"Build silky 30fps MCI slow-mo hold {key} ({src_dur:.2f}s -> {out_dur:.2f}s)",
            )
        seg_files.append(out_seg)

    inputs, flt = [], []
    for i, s in enumerate(seg_files):
        inputs.extend(["-i", s])
        flt.append(f"[{i}:v][{i}:a]")
    base_av = os.path.join(WORK_DIR, "tavern_r4_base_av.mp4")
    run_cmd(
        ["ffmpeg", "-y", "-v", "error"] + inputs + [
            "-filter_complex", "".join(flt) + f"concat=n={len(seg_files)}:v=1:a=1[v][a]",
            "-map", "[v]", "-map", "[a]",
            "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            base_av,
        ],
        f"Concat {len(seg_files)} Round-4 Director's Cut segments -> {MAIN_DUR:.2f}s",
    )
    return base_av


def build_overlay_mov():
    total_frames = int(round(MAIN_DUR * FPS))
    ov_mov = os.path.join(WORK_DIR, "overlay_tavern_A_r4.mov")
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS),
        "-i", "-", "-c:v", "png", ov_mov,
    ]
    print(f">> Rendering {total_frames} Round-4 Director's Cut UI frames ({MAIN_DUR:.2f}s)", flush=True)
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(total_frames):
        proc.stdin.write(render_overlay_frame(fi / FPS).tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("Overlay ffmpeg failed")
    return ov_mov


def enhance_audio(base_av):
    enh_wav = os.path.join(WORK_DIR, "tavern_r4_enh.wav")
    inputs = ["-i", base_av]
    filters = [f"[0:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{MAIN_DUR:.3f}[a0]"]
    idx = 1

    click_sfx = os.path.join(UI_DIR, "sfx_ui_click.mp3")
    wrong_sfx = os.path.join(UI_DIR, "sfx_wrong_buzz.mp3")
    chime_sfx = os.path.join(SFX_DIR, "sfx_verify_chime.mp3")

    sfx_events = []
    if os.path.exists(click_sfx):
        # All 5 interactive clicks: LET HER IN, TOWEL, FUR CLOAK, ICED ALE, HOT WINE
        for ms in (3050, 6750, 12400, 19250, 26350):
            sfx_events.append((click_sfx, ms, 0.82))
    if os.path.exists(wrong_sfx):
        sfx_events.append((wrong_sfx, 21200, 0.80))
    if os.path.exists(chime_sfx):
        # Punchy celebration chimes on Towel, Fur Cloak, Hot Wine & Cheek-Kiss MAX!
        for ms, vol in [(7450, 0.56), (13300, 0.56), (27050, 0.65), (31700, 0.75)]:
            sfx_events.append((chime_sfx, ms, vol))

    for path, ms, vol in sfx_events:
        inputs.extend(["-i", path])
        filters.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,volume={vol:.2f},adelay={ms}|{ms}[a{idx}]")
        idx += 1

    mix_in = "".join(f"[a{i}]" for i in range(idx))
    filters.append(f"{mix_in}amix=inputs={idx}:duration=first:normalize=0,atrim=0:{MAIN_DUR:.3f},alimiter=limit=0.95[outa]")
    run_cmd(
        ["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", ";".join(filters), "-map", "[outa]", "-ar", "48000", "-ac", "2", enh_wav],
        f"Mix {len(sfx_events)} tactile clicks, fail buzz & celebration chimes",
    )
    return enh_wav


def measure_lufs(path):
    p = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", path, "-af", "loudnorm=I=-20:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p.stderr, re.S)
    return json.loads(m.group(0))


def build_qc_sheet(video_path):
    beats = [
        (3.15, "01_Door_LetHerIn"),
        (6.85, "02_Click_TOWEL"),
        (8.10, "03_Towel_BigLaugh+28"),
        (10.00,"04_Towel_HeadRub"),
        (12.50,"05_Click_CLOAK_Seamless"),
        (15.20,"06_Cloak_HeadTilt+26"),
        (19.35,"07_Click_ICED_ZeroMug"),
        (20.40,"08_Iced_JawDropShock"),
        (22.70,"09_StormOut_FAILED"),
        (24.30,"10_REWIND_2p35s_Silky"),
        (26.45,"11_Click_HOTWINE"),
        (27.65,"12_OneTake_Sip+32"),
        (30.75,"13_OneTake_LeanIn"),
        (31.85,"14_OneTake_CheekKiss_MAX"),
        (33.70,"15_OneTake_EarWhisper"),
        (37.20,"16_Endcard"),
    ]
    tw, th = 270, 480
    sheet = Image.new("RGB", (tw * 4 + 20, th * 4 + 20), (20, 14, 10))
    draw = ImageDraw.Draw(sheet)
    f_lbl = get_font(FONT_SANS_B, 14)
    for idx, (ts, name) in enumerate(beats):
        tmp = os.path.join(WORK_DIR, f"_qc4_{idx:02d}.jpg")
        run_cmd(
            ["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", video_path, "-vframes", "1", "-q:v", "2", tmp],
            f"QC frame {ts:.2f}s {name}",
        )
        fr = Image.open(tmp).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        r, c = divmod(idx, 4)
        x, y = 4 + c * (tw + 4), 4 + r * (th + 4)
        sheet.paste(fr, (x, y))
        draw.rectangle([x, y + th - 24, x + tw, y + th], fill=(18, 10, 6))
        draw.text((x + 8, y + th - 21), f"{ts:05.2f}s  {name}", font=f_lbl, fill=(255, 224, 138))
    sheet.save(QC_SHEET, quality=92)
    print(f"QC_SHEET: {QC_SHEET}", flush=True)


def main():
    base_av = build_base_av()
    ov_mov = build_overlay_mov()
    enh_wav = enhance_audio(base_av)

    main_comp = os.path.join(WORK_DIR, "tavern_r4_main_comp.mp4")
    run_cmd(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", base_av, "-i", ov_mov, "-i", enh_wav,
            "-filter_complex", "[0:v][1:v]overlay=0:0:shortest=1,format=yuv420p[v]",
            "-map", "[v]", "-map", "2:a",
            "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-t", f"{MAIN_DUR:.3f}",
            main_comp,
        ],
        "Composite Round-4 Director's Cut main video + High-Impact UI",
    )

    end_norm = os.path.join(WORK_DIR, "endcard_norm_clean.mp4")
    if not os.path.exists(end_norm):
        run_cmd(
            [
                "ffmpeg", "-y", "-v", "error", "-ss", "0.22", "-i", ENDCARD,
                "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},format=yuv420p",
                "-af", "aresample=48000,aformat=channel_layouts=stereo,afade=t=in:st=0:d=0.04",
                "-c:v", "libx264", "-crf", "17", "-preset", "medium",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                end_norm,
            ],
            "Normalize clean 4.25s TAVERN LEGEND endcard (trimmed 6 dirty T3658 door frames)",
        )

    raw_full = os.path.join(WORK_DIR, "tavern_r4_full_raw.mp4")
    run_cmd(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", main_comp, "-i", end_norm,
            "-filter_complex", "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]",
            "-map", "[v]", "-map", "[a]",
            "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            raw_full,
        ],
        f"Concat {MAIN_DUR:.2f}s main + 4.5s TAVERN LEGEND endcard",
    )

    m1 = measure_lufs(raw_full)
    ln = (
        f"loudnorm=I=-20:TP=-1.5:LRA=11:"
        f"measured_I={m1['input_i']}:measured_TP={m1['input_tp']}:"
        f"measured_LRA={m1['input_lra']}:measured_thresh={m1['input_thresh']}:"
        f"offset={m1['target_offset']}:linear=true"
    )
    run_cmd(
        [
            "ffmpeg", "-y", "-v", "error", "-i", raw_full,
            "-c:v", "copy", "-af", ln,
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-movflags", "+faststart", OUT_KB,
        ],
        "2-pass loudnorm -> -20 LUFS final MP4",
    )
    m2 = measure_lufs(OUT_KB)
    shutil.copy2(OUT_KB, OUT_DESK)
    dur_final = ffprobe_dur(OUT_KB)
    build_qc_sheet(OUT_KB)
    print(f"LOUDNESS_REPORT: {m1['input_i']} LUFS -> {m2['input_i']} LUFS (TP={m2['input_tp']} dBTP)", flush=True)
    print(f"DELIVERED: {OUT_KB} ({dur_final:.2f}s, {os.path.getsize(OUT_KB)} bytes)", flush=True)
    print(f"DESKTOP:   {OUT_DESK}", flush=True)


if __name__ == "__main__":
    main()
