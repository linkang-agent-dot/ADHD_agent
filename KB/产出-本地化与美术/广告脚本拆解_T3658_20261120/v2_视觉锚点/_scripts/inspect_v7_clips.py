import os, subprocess, sys
from PIL import Image, ImageDraw

V7 = r"C:\ADHD_agent\KB\产出-本地化与美术\广告脚本拆解_T3658_20261120\v2_视觉锚点\v7_barrier_final"
VID_DIR = os.path.join(V7, "videos")
OUT = os.path.join(VID_DIR, "_qc_contact_sheet.jpg")

CLIPS = sorted([f for f in os.listdir(VID_DIR) if f.endswith(".mp4") and not f.startswith("_")])
if not CLIPS:
    print("No mp4 files found")
    sys.exit(1)

W, H = 225, 400  # 9:16 thumbs
COLS = 4  # start, 33%, 66%, end
sheet = Image.new("RGB", (W * COLS + 20, len(CLIPS) * (H + 28) + 20), (18, 20, 26))
draw = ImageDraw.Draw(sheet)

tmp_dir = os.path.join(VID_DIR, "_qc_tmp")
os.makedirs(tmp_dir, exist_ok=True)

for idx, fn in enumerate(CLIPS):
    p = os.path.join(VID_DIR, fn)
    dur_s = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", p],
        text=True,
    ).strip()
    dur = float(dur_s) if dur_s else 4.0
    y0 = 10 + idx * (H + 28)
    draw.text((12, y0), f"{fn} ({dur:.2f}s)", fill=(240, 210, 130))
    fracs = [0.05, 0.35, 0.68, 0.94]
    for c, frac in enumerate(fracs):
        t = max(0.0, min(dur - 0.08, dur * frac))
        out_jpg = os.path.join(tmp_dir, f"{fn}_{c}.jpg")
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", p, "-frames:v", "1", "-q:v", "3", out_jpg],
            check=False,
        )
        if os.path.exists(out_jpg):
            im = Image.open(out_jpg).convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
            sheet.paste(im, (10 + c * W, y0 + 20))
            draw.text((14 + c * W, y0 + 24), f"{t:.2f}s", fill=(255, 255, 100))

sheet.save(OUT, quality=88)
print("WROTE QC SHEET:", OUT, os.path.getsize(OUT))
