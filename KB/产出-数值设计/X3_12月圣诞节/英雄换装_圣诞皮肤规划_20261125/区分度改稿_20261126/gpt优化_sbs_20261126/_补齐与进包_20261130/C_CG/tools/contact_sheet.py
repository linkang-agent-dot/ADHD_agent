"""抽帧总览：每 step 秒一帧，带时间戳。用法: python contact_sheet.py <in.mp4> <out.jpg> [step=1.0] [cols=6] [w=270]"""
import subprocess, sys, json, io
from PIL import Image, ImageDraw, ImageFont
src, out = sys.argv[1], sys.argv[2]
step = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
cols = int(sys.argv[4]) if len(sys.argv) > 4 else 6
tw = int(sys.argv[5]) if len(sys.argv) > 5 else 270
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src], capture_output=True, text=True).stdout)
ts = [round(i * step, 2) for i in range(int(dur / step) + 1) if i * step < dur - 0.05] + [round(dur - 0.08, 2)]
frames = []
for t in ts:
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", src, "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    im = Image.open(io.BytesIO(b)).convert("RGB"); im = im.resize((tw, int(im.height * tw / im.width)))
    d = ImageDraw.Draw(im)
    try: f = ImageFont.truetype("arial.ttf", 18)
    except Exception: f = ImageFont.load_default()
    d.rectangle((0, 0, 70, 24), fill=(0, 0, 0)); d.text((4, 2), f"{t:.1f}s", fill=(255, 255, 0), font=f)
    frames.append(im)
rows = (len(frames) + cols - 1) // cols; th = frames[0].height
sheet = Image.new("RGB", (cols * tw, rows * th), (20, 20, 20))
for i, im in enumerate(frames): sheet.paste(im, ((i % cols) * tw, (i // cols) * th))
sheet.save(out, quality=88); print(out, len(frames))
