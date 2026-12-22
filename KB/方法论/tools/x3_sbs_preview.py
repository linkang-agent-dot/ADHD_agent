# -*- coding: utf-8 -*-
r"""SBS（左彩右 alpha）→ 深灰底透明效果预览 mp4 + 抽帧平铺 png。用法: python x3_sbs_preview.py <sbs.mp4> [--frames 15,90,150,200,260,380]"""
import argparse, os, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
FF = r"C:\x3-project\client\Tools\VideoTools\ffmpeg\ffmpeg.exe"
ap = argparse.ArgumentParser(); ap.add_argument("sbs"); ap.add_argument("--frames", default="15,90,150,200,260,380"); a = ap.parse_args()
base = os.path.splitext(a.sbs)[0]; prev = base + "_透明效果预览.mp4"; tile = base + "_抽帧.png"
subprocess.run([FF, "-v", "error", "-y", "-i", a.sbs, "-filter_complex",
    "[0]split[x][y];[x]crop=iw/2:ih:0:0[c];[y]crop=iw/2:ih:iw/2:0,format=gray[a];[c][a]alphamerge[fg];color=0x2a2a33:s=608x1080:r=30[bg];[bg][fg]overlay=shortest=1:format=auto",
    "-c:v", "libx264", "-crf", "22", "-pix_fmt", "yuv420p", prev], check=True)
fr = a.frames.split(","); sel = "+".join(r"eq(n\,%s)" % x for x in fr)
subprocess.run([FF, "-v", "error", "-y", "-i", prev, "-vf", f"select='{sel}',scale=-1:540,tile={len(fr)}x1", "-frames:v", "1", tile], check=True)
print(prev); print(tile)
