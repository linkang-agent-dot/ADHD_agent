# 逐帧 PNG → mp4（H.264）+ 关键帧拼图 + 审阅 HTML。python make_review.py <渲染目录> <输出目录> <标题> <说明>
# （复制自 December-NoReplace-Raffle/ship_concept/anim_BL/scripts/make_review.py，标题 / 说明改成参数）
import os
import subprocess
import sys

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

SRC, OUT, TITLE, DESC = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
os.makedirs(OUT, exist_ok=True)
FF = imageio_ffmpeg.get_ffmpeg_exe()
ACTS = [("idle", "待机 idle（60 帧循环）"), ("walk", "行进 walk（40 帧循环）"), ("attack", "攻击 attack（36 帧）")]
VIEWS = [("hero", "3/4 视角"), ("map", "大地图俯 50°")]
font = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 22)
cells = []
for a, an in ACTS:
    for v, vn in VIEWS:
        d = os.path.join(SRC, "%s_%s" % (a, v))
        if not os.path.isdir(d):
            continue
        mp4 = os.path.join(OUT, "%s_%s.mp4" % (a, v))
        # 攻击末尾停 0.5 秒再循环，便于看清
        extra = ["-vf", "tpad=stop_mode=clone:stop_duration=0.5"] if a == "attack" else []
        subprocess.run([FF, "-y", "-loglevel", "error", "-framerate", "30", "-i", os.path.join(d, "f_%04d.png")] + extra +
                       ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart", mp4], check=True)
        frames = sorted(f for f in os.listdir(d) if f.endswith(".png"))
        picks = [frames[int(i * (len(frames) - 1) / 3)] for i in range(4)]
        cells.append((a, an, v, vn, [os.path.join(d, p) for p in picks]))
        print("MP4", mp4, len(frames))

# 关键帧拼图：每行一个动作 × 机位，4 帧
S = 300
sheet = Image.new("RGB", (4 * S, len(cells) * (S + 34)), (16, 16, 20))
for r, (a, an, v, vn, ps) in enumerate(cells):
    y = r * (S + 34)
    ImageDraw.Draw(sheet).text((8, y + 4), "%s · %s" % (an, vn), fill=(240, 220, 160), font=font)
    for c, p in enumerate(ps):
        sheet.paste(Image.open(p).convert("RGB").resize((S, S)), (c * S, y + 34))
sheet.save(os.path.join(OUT, "keyframes.jpg"), quality=86)

html = ["<!doctype html><meta charset='utf-8'><title>%s</title>" % TITLE,
        "<style>body{background:#14161c;color:#e8dcb0;font-family:'Microsoft YaHei',sans-serif;margin:20px}"
        "h1{font-size:20px}h2{font-size:16px;margin:18px 0 6px}.row{display:flex;gap:12px;flex-wrap:wrap}"
        "figure{margin:0}figcaption{font-size:13px;color:#aab;margin-top:4px}video{width:420px;height:420px;background:#000;border-radius:6px}"
        "p{color:#bbc;font-size:13px;max-width:900px}</style>",
        "<h1>%s</h1>" % TITLE, "<p>%s</p>" % DESC]
for a, an in ACTS:
    html.append("<h2>%s</h2><div class='row'>" % an)
    for v, vn in VIEWS:
        f = "%s_%s.mp4" % (a, v)
        if os.path.exists(os.path.join(OUT, f)):
            html.append("<figure><video src='%s' autoplay loop muted playsinline></video><figcaption>%s</figcaption></figure>" % (f, vn))
    html.append("</div>")
open(os.path.join(OUT, "review.html"), "w", encoding="utf-8").write("\n".join(html))
print("HTML", os.path.join(OUT, "review.html"))
