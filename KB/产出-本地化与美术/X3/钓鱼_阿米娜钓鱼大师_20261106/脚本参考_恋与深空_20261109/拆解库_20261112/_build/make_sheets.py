# 用法:
#   整段两秒一帧:   python make_sheets.py <mp4> <输出目录> 2
#   某段一秒一帧:   python make_sheets.py <mp4> <输出目录> 1 --ss 14 --to 22 --tag d14
# 每张拼图 6x5=30 帧，左上角黄字是该帧在原片里的时间；帧文件在 <输出目录>\f（整段）或 <输出目录>\<tag>（区段）
import sys, os, subprocess, glob, argparse
from PIL import Image, ImageDraw, ImageFont
ap = argparse.ArgumentParser(); ap.add_argument("mp4"); ap.add_argument("out"); ap.add_argument("step", nargs="?", type=float, default=2.0)
ap.add_argument("--ss", type=float, default=0.0); ap.add_argument("--to", type=float); ap.add_argument("--tag", default="f")
a = ap.parse_args()
fd = os.path.join(a.out, a.tag); os.makedirs(fd, exist_ok=True)
for old in glob.glob(os.path.join(fd, "*.jpg")): os.remove(old)
cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(a.ss), "-i", a.mp4]
if a.to is not None: cmd += ["-t", str(a.to - a.ss)]
cmd += ["-vf", f"fps=1/{a.step},scale=-2:300", os.path.join(fd, "%04d.jpg")]
subprocess.run(cmd, check=True)
fs = sorted(glob.glob(os.path.join(fd, "*.jpg")))
try: font = ImageFont.truetype("arial.ttf", 22)
except Exception: font = ImageFont.load_default()
w, h = Image.open(fs[0]).size; cols, rows = 6, 5
pre = "sheet" if a.tag == "f" else f"sheet_{a.tag}"
for s in range(0, len(fs), cols * rows):
    sheet = Image.new("RGB", (cols * w, rows * h), "black"); d = ImageDraw.Draw(sheet)
    for i, f in enumerate(fs[s:s + cols * rows]):
        x, y = (i % cols) * w, (i // cols) * h; sheet.paste(Image.open(f), (x, y))
        t = a.ss + (s + i) * a.step + a.step / 2; lab = f"{int(t // 60)}:{int(t % 60):02d}"
        d.rectangle((x, y, x + 62, y + 26), fill="black"); d.text((x + 4, y + 1), lab, fill="yellow", font=font)
    sheet.save(os.path.join(a.out, f"{pre}_{s // (cols * rows) + 1:02d}.jpg"), quality=80)
print(len(fs), "frames", w, h, "->", a.out)
