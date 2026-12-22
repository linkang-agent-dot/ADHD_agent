import json
import math
import os
import re
import shutil
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont

V7 = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\v7_barrier_final"
VID_DIR = os.path.join(V7, "videos")
AUD_DIR = os.path.join(V7, "audio")
ENDCARD = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\_refs\endcard_4p5s_tavern_legend.mp4"
WORK_DIR = os.path.join(V7, "_assembly")
os.makedirs(WORK_DIR, exist_ok=True)

OUT_KB = os.path.join(V7, "X3_上船检疫_海妖伪装_v7_成片_38s.mp4")
OUT_DESK = r"C:\Users\linkang\Desktop\X3_Siren_Quarantine_v7_FINAL.mp4"

W, H, FPS = 720, 1280, 30

FONT_SERIF_B = r"C:\Windows\Fonts\constanb.ttf"
FONT_SANS_B = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_SANS = r"C:\Windows\Fonts\segoeui.ttf"


def get_font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


# Verified winning Seedance 2.5 takes WITH native 3D scale light-sweep ('擦光'), English lip-sync & native audio!
# (key, filename, start_s, dur_s, native_vol)
TIMELINE = [
    ("s01",    "clip_01_glint.mp4", 0.0, 3.6, 1.15),  # 00.0 - 03.6s (cuff 3D sheen + "Please... let me aboard.")
    ("s02",    "clip_02_glint.mp4", 0.0, 3.4, 0.90),  # 03.6 - 07.0s (cuff 3D sheen + ELARA verify)
    ("s03",    "clip_03_t2.mp4",    0.0, 5.0, 1.00),  # 07.0 - 12.0s (green switch + enter left door)
    ("s04",    "clip_04_glint.mp4", 0.0, 3.0, 1.05),  # 12.0 - 15.0s (glass slam + neck 3D sheen)
    ("s05",    "clip_05_glint.mp4", 0.0, 3.4, 1.12),  # 15.0 - 18.4s (neck 3D sheen + "You let the wrong one in!")
    ("s06_07", "clip_06_07_t1.mp4", 0.0, 6.0, 1.05),  # 18.4 - 24.4s (DECK MIRROR continuous Siren morph)
    ("s08",    "clip_08.mp4",       0.0, 2.0, 0.95),  # 24.4 - 26.4s (closed CREW ONLY knocks + muffled VO)
    ("s09",    "clip_09_glint.mp4", 0.0, 3.8, 1.10),  # 26.4 - 30.2s ("Please—she's not me!" + neck 3D sheen + click)
    ("s10",    "clip_10_sync.mp4",  0.0, 4.0, 1.15),  # 30.2 - 34.2s (CREW door opens, twin Sirens, "Thank you, Captain.")
]
MAIN_DUR = sum(x[3] for x in TIMELINE)  # 34.2s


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


def draw_gold_box(draw, box, fill=(11, 14, 20, 224), border=(212, 175, 99, 255), inner=(115, 92, 48, 180), radius=10):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=fill, outline=border, width=2)
    draw.rounded_rectangle([x0 + 4, y0 + 4, x1 - 4, y1 - 4], radius=max(2, radius - 3), outline=inner, width=1)


def draw_button(draw, box, label, font, active=False, clicked=False):
    x0, y0, x1, y1 = box
    if clicked:
        fill = (218, 178, 86, 250)
        txt_col = (18, 14, 8, 255)
        border = (255, 235, 170, 255)
    elif active:
        fill = (42, 33, 18, 242)
        txt_col = (248, 226, 162, 255)
        border = (232, 192, 102, 255)
    else:
        fill = (16, 20, 27, 228)
        txt_col = (215, 208, 192, 245)
        border = (158, 130, 74, 220)
    draw.rounded_rectangle([x0, y0, x1, y1], radius=8, fill=fill, outline=border, width=2)
    bbox = draw.textbbox((0, 0), label, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((x0 + x1 - tw) / 2, (y0 + y1 - th) / 2 - 2), label, font=font, fill=txt_col)


def draw_cursor(draw, cx, cy, clicking=False):
    if clicking:
        draw.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], outline=(248, 214, 120, 225), width=3)
        draw.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=(248, 214, 120, 95))
    pts = [
        (cx, cy), (cx, cy + 34), (cx + 9, cy + 25),
        (cx + 17, cy + 38), (cx + 22, cy + 35), (cx + 14, cy + 22), (cx + 26, cy + 22),
    ]
    spts = [(x + 2, y + 2) for x, y in pts]
    draw.polygon(spts, fill=(0, 0, 0, 150))
    draw.polygon(pts, fill=(252, 246, 232, 255), outline=(28, 22, 14, 255))


def lerp(a, b, u):
    u = max(0.0, min(1.0, u))
    u = u * u * (3 - 2 * u)
    return a + (b - a) * u


def render_overlay_frame(t):
    """Pure black-gold gameplay HUD matching T3712 & T3658. Zero subtitles, zero 2D fake glints."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    f_top = get_font(FONT_SANS_B, 21)
    f_serif_lg = get_font(FONT_SERIF_B, 42)
    f_serif_md = get_font(FONT_SERIF_B, 27)
    f_btn = get_font(FONT_SANS_B, 24)
    f_sm = get_font(FONT_SANS_B, 19)
    f_xs = get_font(FONT_SANS, 18)

    # 1) TOP STATUS BAR
    if t < 18.4:
        if t < 15.0:
            draw_gold_box(d, (20, 26, W - 20, 82), fill=(10, 13, 18, 215))
            d.text((38, 41), "ARK GATE  |  03:00 AM", font=f_top, fill=(238, 224, 192, 255))
            if t < 7.5:
                d.ellipse([W - 196, 46, W - 182, 60], fill=(224, 62, 62, 255))
                d.text((W - 172, 41), "GATE LOCKED", font=f_top, fill=(240, 195, 190, 255))
            elif t < 12.0:
                d.ellipse([W - 238, 46, W - 224, 60], fill=(56, 210, 118, 255))
                d.text((W - 214, 41), "ACCESS GRANTED", font=f_top, fill=(175, 248, 200, 255))
            else:
                d.ellipse([W - 256, 46, W - 242, 60], fill=(240, 185, 65, 255))
                d.text((W - 232, 41), "LOG: ELARA IN", font=f_top, fill=(252, 220, 135, 255))
        else:
            pulse = int(30 * math.sin(t * 14))
            draw_gold_box(
                d, (20, 26, W - 20, 84),
                fill=(78 + pulse // 2, 12, 16, 232),
                border=(245, 72, 72, 255),
                inner=(165, 36, 36, 200),
            )
            d.text((38, 42), "! IDENTITY ALERT", font=f_top, fill=(255, 180, 175, 255))
            d.text((W - 266, 42), "ELARA ALREADY IN", font=f_top, fill=(255, 235, 210, 255))

    elif 18.4 <= t < 24.4:
        # DECK MIRROR bronze surveillance frame
        bc = (196, 158, 86, 210)
        d.rectangle([14, 18, W - 14, H - 18], outline=bc, width=3)
        d.rectangle([22, 26, W - 22, H - 26], outline=(110, 88, 48, 140), width=1)
        L = 34
        for (cx, cy, dx, dy) in [(26, 30, 1, 1), (W - 26, 30, -1, 1), (26, H - 30, 1, -1), (W - 26, H - 30, -1, -1)]:
            d.line([(cx, cy), (cx + dx * L, cy)], fill=(242, 208, 128, 255), width=4)
            d.line([(cx, cy), (cx, cy + dy * L)], fill=(242, 208, 128, 255), width=4)
        draw_gold_box(d, (34, 40, W - 34, 94), fill=(12, 15, 20, 218))
        d.text((52, 54), "DECK MIRROR  |  CREW DECK", font=f_top, fill=(242, 218, 158, 255))
        if int(t * 2.5) % 2 == 0:
            d.ellipse([W - 134, 59, W - 120, 73], fill=(245, 55, 55, 255))
        d.text((W - 110, 54), "LIVE", font=f_top, fill=(255, 195, 195, 255))
        draw_gold_box(d, (34, H - 92, W - 34, H - 40), fill=(52, 14, 16, 215), border=(220, 80, 72, 230))
        msg = "IDENTITY CONFLICT  -  PASSENGER 01 INSIDE"
        bb = d.textbbox((0, 0), msg, font=f_sm)
        d.text(((W - (bb[2] - bb[0])) / 2, H - 77), msg, font=f_sm, fill=(255, 215, 205, 255))

    elif 24.4 <= t < 26.4:
        draw_gold_box(d, (20, 26, W - 20, 82), fill=(55, 14, 16, 224), border=(232, 82, 76, 240))
        msg = "LOCKED DOOR  |  CREW ONLY"
        bb = d.textbbox((0, 0), msg, font=f_top)
        d.text(((W - (bb[2] - bb[0])) / 2, 41), msg, font=f_top, fill=(255, 222, 210, 255))

    elif 26.4 <= t < 30.2:
        draw_gold_box(d, (20, 26, W - 20, 82), fill=(12, 15, 20, 220))
        d.text((38, 41), "ARK GATE  |  03:00 AM", font=f_top, fill=(238, 224, 192, 255))
        d.text((W - 238, 41), "SIREN INSIDE!", font=f_top, fill=(255, 118, 108, 255))

    # 2) BOTTOM INTERACTIVE CARDS & CURSORS
    # S01 (0.0 - 3.6s): [ CHECK PASS ] appears at 1.9s, clicked at 3.18s
    if 1.9 <= t < 3.6:
        draw_gold_box(d, (36, 1106, W - 36, 1244))
        d.text((58, 1122), "PASSENGER 01   |   INSPECT PASS BEFORE BOARDING", font=f_xs, fill=(212, 192, 148, 245))
        clicked = t >= 3.18
        draw_button(d, (58, 1160, W - 58, 1224), "CHECK PASS", f_btn, active=True, clicked=clicked)
        if t >= 2.6:
            u = (t - 2.6) / 0.58
            draw_cursor(d, lerp(W - 95, W / 2 + 12, u), lerp(1250, 1192, u), clicking=(3.18 <= t <= 3.5))

    # S02 (3.6 - 7.0s): below ELARA pass
    elif 3.7 <= t < 7.0:
        if t < 5.2:
            draw_gold_box(d, (36, 1118, W - 36, 1240))
            d.text((58, 1134), "VERIFYING SEAL  |  ELARA", font=f_sm, fill=(242, 220, 168, 255))
            pct = max(0.0, min(1.0, (t - 3.75) / 1.38))
            d.text((W - 112, 1134), f"{int(pct * 100)}%", font=f_sm, fill=(242, 202, 108, 255))
            d.rounded_rectangle([58, 1176, W - 58, 1206], radius=6, fill=(28, 32, 42, 255), outline=(145, 118, 66, 220), width=1)
            fill_w = max(14, int((W - 116) * pct))
            d.rounded_rectangle([60, 1178, 60 + fill_w, 1204], radius=5, fill=(216, 174, 78, 255))
        else:
            draw_gold_box(d, (36, 1104, W - 36, 1246), border=(82, 212, 132, 245))
            d.text((58, 1119), "MATCH VERIFIED  |  ELARA · CONCH SEAL", font=f_sm, fill=(132, 244, 172, 255))
            clicked = t >= 6.55
            draw_button(d, (58, 1160, W - 58, 1226), "LET HER ABOARD", f_btn, active=True, clicked=clicked)
            if t >= 6.0:
                u = (t - 6.0) / 0.55
                draw_cursor(d, lerp(W - 90, W / 2 + 15, u), lerp(1254, 1192, u), clicking=(6.55 <= t <= 6.9))

    # S04 (12.0 - 15.0s): urgent [ CHECK PASS ]
    elif 13.0 <= t < 15.0:
        draw_gold_box(d, (36, 1106, W - 36, 1244), border=(240, 185, 72, 255))
        d.text((58, 1122), "PASSENGER 02   |   CHECK EVERY PASSENGER", font=f_xs, fill=(246, 214, 138, 255))
        clicked = t >= 14.58
        draw_button(d, (58, 1160, W - 58, 1224), "CHECK PASS", f_btn, active=True, clicked=clicked)
        if t >= 14.02:
            u = (t - 14.02) / 0.56
            draw_cursor(d, lerp(W - 85, W / 2 + 10, u), lerp(1250, 1192, u), clicking=(14.58 <= t <= 14.95))

    # S05 (15.0 - 18.4s): DUPLICATE PASS dual-column + [ CHECK DECK MIRROR ]
    elif 15.15 <= t < 18.4:
        draw_gold_box(d, (26, 1102, W - 26, 1254), fill=(52, 10, 14, 238), border=(245, 72, 72, 255), inner=(160, 38, 38, 200))
        d.text((46, 1114), "DUPLICATE PASS  |  ONE PASS, TWO IDENTICAL GUESTS", font=f_xs, fill=(255, 175, 168, 255))
        if t < 16.8:
            d.rounded_rectangle([46, 1146, W // 2 - 8, 1236], radius=6, fill=(24, 12, 16, 230), outline=(195, 65, 65, 220), width=1)
            d.rounded_rectangle([W // 2 + 8, 1146, W - 46, 1236], radius=6, fill=(24, 12, 16, 230), outline=(245, 185, 75, 230), width=1)
            d.text((62, 1156), "ADMITTED (INSIDE)", font=f_xs, fill=(255, 145, 140, 255))
            d.text((62, 1186), "ELARA · CONCH SEAL", font=f_sm, fill=(255, 240, 235, 255))
            d.text((W // 2 + 24, 1156), "CURRENT (AT GATE)", font=f_xs, fill=(255, 212, 130, 255))
            d.text((W // 2 + 24, 1186), "ELARA · CONCH SEAL", font=f_sm, fill=(255, 240, 235, 255))
        else:
            clicked = t >= 17.95
            draw_button(d, (46, 1154, W - 46, 1232), "CHECK DECK MIRROR", f_btn, active=True, clicked=clicked)
            if t >= 17.4:
                u = (t - 17.4) / 0.55
                draw_cursor(d, lerp(W - 85, W / 2 + 12, u), lerp(1260, 1192, u), clicking=(17.95 <= t <= 18.35))

    # S09 (26.4 - 30.2s): Wrong Choice Dual Buttons
    elif 26.9 <= t < 30.2:
        draw_gold_box(d, (26, 1098, W - 26, 1248))
        prompt = "SIREN INSIDE  -  WHO IS AT THE GATE?"
        bb = d.textbbox((0, 0), prompt, font=f_sm)
        d.text(((W - (bb[2] - bb[0])) / 2, 1112), prompt, font=f_sm, fill=(246, 218, 152, 255))
        clicked = t >= 29.55
        draw_button(d, (44, 1152, W // 2 - 10, 1228), "LET HER ABOARD", f_sm, active=True, clicked=clicked)
        draw_button(d, (W // 2 + 10, 1152, W - 44, 1228), "KEEP LOCKED", f_sm, active=False, clicked=False)
        if t >= 28.85:
            u = (t - 28.85) / 0.70
            draw_cursor(d, lerp(W // 2 + 120, W // 4 + 22, u), lerp(1252, 1190, u), clicking=(29.55 <= t <= 30.1))

    # S10 (32.5 - 34.2s): T3658-style crimson-gold failure banner at top (clear of twin Sirens' faces!)
    elif 32.5 <= t <= 34.25:
        u = min(1.0, (t - 32.5) / 0.22)
        y_off = int(lerp(-35, 0, u))
        alpha = int(238 * u)
        draw_gold_box(
            d,
            (32, 76 + y_off, W - 32, 212 + y_off),
            fill=(44, 8, 11, alpha),
            border=(235, 68, 68, int(255 * u)),
            inner=(212, 175, 99, int(210 * u)),
            radius=12,
        )
        t1 = "WRONG CHOICE"
        b1 = d.textbbox((0, 0), t1, font=f_serif_lg)
        d.text(((W - (b1[2] - b1[0])) / 2, 94 + y_off), t1, font=f_serif_lg, fill=(255, 86, 78, int(255 * u)))
        t2 = "SIRENS ABOARD"
        b2 = d.textbbox((0, 0), t2, font=f_serif_md)
        d.text(((W - (b2[2] - b2[0])) / 2, 156 + y_off), t2, font=f_serif_md, fill=(246, 222, 162, int(255 * u)))

    return im


def build_base_av():
    seg_files = []
    for key, fn, start_s, dur_s, vol in TIMELINE:
        src = os.path.join(VID_DIR, fn)
        if not os.path.exists(src):
            raise FileNotFoundError(f"Missing clip: {src}")
        out_seg = os.path.join(WORK_DIR, f"seg_av3d_{key}.mp4")
        vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},format=yuv420p"
        af = (
            f"aresample=48000,aformat=channel_layouts=stereo,"
            f"volume={vol:.2f},"
            f"afade=t=in:st=0:d=0.04,afade=t=out:st={max(0.1, dur_s - 0.05):.3f}:d=0.05"
        )
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-ss", f"{start_s:.3f}", "-i", src,
            "-t", f"{dur_s:.3f}",
            "-vf", vf, "-af", af,
            "-c:v", "libx264", "-crf", "16", "-preset", "fast",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            out_seg,
        ]
        run_cmd(cmd, f"Normalize AV segment {key} ({fn} -> {dur_s}s)")
        seg_files.append(out_seg)

    inputs, flt = [], []
    for i, s in enumerate(seg_files):
        inputs.extend(["-i", s])
        flt.append(f"[{i}:v][{i}:a]")
    flt_str = "".join(flt) + f"concat=n={len(seg_files)}:v=1:a=1[v][a]"
    base_av = os.path.join(WORK_DIR, "main_base_av3d.mp4")
    run_cmd(
        ["ffmpeg", "-y", "-v", "error"] + inputs + [
            "-filter_complex", flt_str,
            "-map", "[v]", "-map", "[a]",
            "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            base_av,
        ],
        f"Concatenate {len(seg_files)} native-3D-glint AV clips -> {MAIN_DUR:.1f}s",
    )
    return base_av


def build_overlay_mov():
    total_frames = int(round(MAIN_DUR * FPS))
    ov_mov = os.path.join(WORK_DIR, "overlay_ui_v7_clean.mov")
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS),
        "-i", "-",
        "-c:v", "png",
        ov_mov,
    ]
    print(f">> Rendering {total_frames} clean UI-only RGBA frames ({MAIN_DUR:.1f}s)", flush=True)
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(total_frames):
        proc.stdin.write(render_overlay_frame(fi / FPS).tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("Overlay ffmpeg failed")
    return ov_mov


def enhance_audio(base_av):
    """Keep Seedance's frame-locked native audio (incl. native scale shimmer SFX!); layer only S08 door VO + subtle UI chimes."""
    enh_wav = os.path.join(WORK_DIR, "main_enhanced3d.wav")
    inputs = ["-i", base_av]
    filters = [f"[0:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{MAIN_DUR:.3f}[a0]"]
    idx = 1

    extras = [
        ("sfx_verify_chime.mp3", 5200, 0.42, ""),
        ("sfx_alert_alarm.mp3", 15100, 0.30, "atrim=0:1.6,"),
        # Muffled behind-door female whisper "Don't let her in." during S08 (24.6s)
        ("vo_03_door.mp3", 24600, 1.40, "lowpass=f=1500,highpass=f=220,"),
        # Subtle extra failure boom when WRONG CHOICE banner slams in at 32.5s
        ("sfx_door_open_boom.mp3", 32450, 0.34, "atrim=1.6:3.4,asetpts=PTS-STARTPTS,"),
    ]
    for fn, delay_ms, vol, pre in extras:
        p = os.path.join(AUD_DIR, fn)
        if os.path.exists(p):
            inputs.extend(["-i", p])
            filters.append(f"[{idx}:a]{pre}aresample=48000,aformat=channel_layouts=stereo,volume={vol},adelay={delay_ms}|{delay_ms}[a{idx}]")
            idx += 1

    mix_in = "".join(f"[a{i}]" for i in range(idx))
    filters.append(f"{mix_in}amix=inputs={idx}:duration=first:normalize=0,atrim=0:{MAIN_DUR:.3f},alimiter=limit=0.95[outa]")
    run_cmd(
        ["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", ";".join(filters), "-map", "[outa]", "-ar", "48000", "-ac", "2", enh_wav],
        "Layer S08 behind-door whisper + subtle UI chimes onto native Seedance audio",
    )
    return enh_wav


def measure_lufs(path):
    p = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", path, "-af", "loudnorm=I=-20:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p.stderr, re.S)
    if not m:
        raise RuntimeError(f"Could not parse loudnorm JSON:\n{p.stderr[-800:]}")
    return json.loads(m.group(0))


def main():
    base_av = build_base_av()
    ov_mov = build_overlay_mov()
    enh_wav = enhance_audio(base_av)

    main_comp = os.path.join(WORK_DIR, "main_comp_v7_3d.mp4")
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
        "Composite main video + clean black-gold UI + native audio",
    )

    end_norm = os.path.join(WORK_DIR, "endcard_norm.mp4")
    if not os.path.exists(end_norm):
        run_cmd(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", ENDCARD,
                "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},format=yuv420p",
                "-af", "aresample=48000,aformat=channel_layouts=stereo",
                "-c:v", "libx264", "-crf", "17", "-preset", "medium",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                end_norm,
            ],
            "Normalize 4.5s TAVERN LEGEND endcard",
        )

    raw_full = os.path.join(WORK_DIR, "full_raw_v7_3d.mp4")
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
        "Concatenate 34.2s main + 4.5s TAVERN LEGEND endcard",
    )

    m1 = measure_lufs(raw_full)
    print(f"RAW LOUDNESS: I={m1['input_i']} LUFS, TP={m1['input_tp']} dBTP", flush=True)
    ln = (
        f"loudnorm=I=-20:TP=-1.5:LRA=11:"
        f"measured_I={m1['input_i']}:measured_TP={m1['input_tp']}:"
        f"measured_LRA={m1['input_lra']}:measured_thresh={m1['input_thresh']}:"
        f"offset={m1['target_offset']}:linear=true"
    )
    run_cmd(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", raw_full,
            "-c:v", "copy",
            "-af", ln,
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-movflags", "+faststart",
            OUT_KB,
        ],
        "2-pass loudnorm -> -20 LUFS final MP4",
    )
    m2 = measure_lufs(OUT_KB)
    shutil.copy2(OUT_KB, OUT_DESK)
    dur_final = ffprobe_dur(OUT_KB)
    print(f"LOUDNESS_REPORT: {m1['input_i']} LUFS -> {m2['input_i']} LUFS (TP={m2['input_tp']} dBTP)", flush=True)
    print(f"DELIVERED: {OUT_KB} ({dur_final:.2f}s, {os.path.getsize(OUT_KB)} bytes)", flush=True)
    print(f"DESKTOP:   {OUT_DESK}", flush=True)


if __name__ == "__main__":
    main()
