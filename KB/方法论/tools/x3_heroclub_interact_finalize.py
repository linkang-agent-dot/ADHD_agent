# -*- coding: utf-8 -*-
r"""女仆俱乐部「专属互动」三层视频（共饮/耳语/亲昵）进包规格化：seedance 9:16 实底源片 → 1000×1600 / 30fps / H.264 High@L4.0 / 无音轨。
规格对齐现役 video_heroclub_{hani_103601,luna_104503}_interact_*.mp4（2026-10-20 ffprobe 实测：1000x1600, 30fps, High, L4.0）。
做法：等比放大到宽 1000（cover），按 --top 比例从上往下裁 1600 高（默认 0.35 = 偏上取，保头部）；可选 --hold N 尾帧定格 N 秒（SOP：只有层3定格 1s）。
用法: python x3_heroclub_interact_finalize.py <源片.mp4> <输出.mp4> [--top 0.35] [--hold 0] [--trim-end 0]
另：--still <图> <输出.png> 把 9:16 场景首帧同口径裁成 1000x1600（未解锁首帧用）。
"""
import argparse, subprocess, sys, json
from PIL import Image

W, H = 1000, 1600


def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration", "-of", "json", p], capture_output=True, text=True)
    j = json.loads(r.stdout)
    s = j["streams"][0]
    return s["width"], s["height"], float(j["format"]["duration"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("dst")
    ap.add_argument("--top", type=float, default=0.35)
    ap.add_argument("--hold", type=float, default=0)
    ap.add_argument("--trim-end", type=float, default=0)
    ap.add_argument("--still", action="store_true")
    a = ap.parse_args()
    if a.still:
        im = Image.open(a.src).convert("RGB")
        s = max(W / im.width, H / im.height)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        y = round((im.height - H) * a.top); x = (im.width - W) // 2
        im.crop((x, y, x + W, y + H)).save(a.dst); print("still ->", a.dst); return
    w, h, d = probe(a.src)
    sh = round(h * W / w)
    if sh < H:  # 源片比 5:8 更宽：按高 cover
        vf = f"scale=-2:{H}:flags=lanczos,crop={W}:{H}"
    else:
        y = int((sh - H) * a.top)
        vf = f"scale={W}:{sh}:flags=lanczos,crop={W}:{H}:0:{y}"
    vf += ",fps=30"
    if a.hold:
        vf += f",tpad=stop_mode=clone:stop_duration={a.hold}"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", a.src]
    if a.trim_end:
        cmd += ["-t", "%.3f" % (d - a.trim_end)]
    cmd += ["-an", "-vf", vf, "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.0", "-x264-params", "ref=1",
            "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "slow", "-movflags", "+faststart", a.dst]
    subprocess.run(cmd, check=True)
    print(a.dst, probe(a.dst))


if __name__ == "__main__":
    main()
