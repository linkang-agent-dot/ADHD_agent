"""说话片去「奇怪的停顿」：把台词内过长的静音压到上限、把段尾话说完后的干等裁掉；音画同步裁剪。

用法：python x3_talk_pause_trim.py <in.mp4> <out.mp4> [--max-pause 0.35] [--tail 0.25] [--xfade 3]
- 用 silencedetect(-42dB, ≥0.25s) 找静音段；台词内静音 > max-pause 的，只保留 max-pause，
  删去中间部分；删除的起止帧在允许范围内挑「画面最接近」的一对（灰度 MAD 最小），再做 xfade 帧交叉淡化掩盖口型/头部微动。
- 段尾：最后一句结束后只留 tail 秒。
- 打印每处删减与切点 MAD。切点 MAD>4 的会标 WARN，需人工复看。

为什么（2026-11-10）：豆包把「……」演成 1~3 秒停顿，OmniHuman 说话片又会在台词后继续空嘴待机；
用户对阿米娜指出「奇怪的停顿」。规则：台词内停顿 ≤0.4s，段尾静止 ≤0.3s。
"""
import argparse
import os
import re
import subprocess
import tempfile

import numpy as np


def run(*a):
    return subprocess.run(a, capture_output=True, text=True)


def silences(path):
    err = run("ffmpeg", "-hide_banner", "-i", path, "-af", "silencedetect=n=-42dB:d=0.25", "-f", "null", "-").stderr
    st = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", err)]
    en = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", err)]
    return list(zip(st, en + [None] * (len(st) - len(en))))


def frames_gray(path, w=180):
    info = run("ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height,r_frame_rate",
               "-of", "csv=p=0", path).stdout.strip().split(",")
    W, H = int(info[0]), int(info[1])
    num, den = info[2].split("/")
    fps = float(num) / float(den)
    h = int(H * w / W) // 2 * 2
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-an", "-vf", f"scale={w}:{h},format=gray", "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    n = len(raw) // (w * h)
    return np.frombuffer(raw[: n * w * h], np.uint8).reshape(n, h, w).astype(np.float32), fps


def frames_gray_crop(path, x, y, w, h):
    info = run("ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", path).stdout.strip()
    num, den = info.split("/")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-an", "-vf", f"crop={w}:{h}:{x}:{y},format=gray", "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    n = len(raw) // (w * h)
    return np.frombuffer(raw[: n * w * h], np.uint8).reshape(n, h, w).astype(np.float32), float(num) / float(den)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--max-pause", type=float, default=0.35)
    ap.add_argument("--tail", type=float, default=0.25)
    ap.add_argument("--xfade", type=int, default=3)
    ap.add_argument("--mouth", help="嘴部区域 x,y,w,h（原视频像素）；给了就按「嘴部差×3 + 全帧差」挑切点，避免口型重影")
    a = ap.parse_args()
    dur = float(run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.src).stdout)
    F, fps = frames_gray(a.src)
    M = None
    if a.mouth:
        mx, my, mw, mh = map(int, a.mouth.split(","))
        M, _ = frames_gray_crop(a.src, mx, my, mw, mh)
    sil = silences(a.src)
    keep = []          # [(t0, t1)] 保留区间
    cur = 0.0
    end_speech = dur
    for s, e in sil:
        if e is None or e >= dur - 0.05:          # 段尾静音
            end_speech = s
            continue
        if s < 0.05:                              # 段首静音不动
            continue
        if e - s <= a.max_pause:
            continue
        # 在 [s+0.1, e-0.1] 内找 MAD 最小的一对帧 (i, j)，j-i ≈ (e-s-max_pause)*fps
        cut = (e - s - a.max_pause)
        lo, hi = int((s + 0.08) * fps), int((e - 0.08) * fps)
        k = max(1, int(round(cut * fps)))
        best = None
        for i in range(lo, max(lo + 1, hi - k + 1)):
            j = i + k
            if j >= len(F):
                break
            m = float(np.abs(F[i] - F[j]).mean())
            if M is not None:
                m = m + 3 * float(np.abs(M[i] - M[j]).mean())
            if best is None or m < best[0]:
                best = (m, i, j)
        if best is None:
            continue
        m, i, j = best
        keep.append((cur, i / fps))
        cur = j / fps
        print(f"pause {s:.2f}-{e:.2f}s ({e - s:.2f}s) -> cut {i / fps:.2f}..{j / fps:.2f}  score {m:.2f}{'  WARN' if m > (16 if M is not None else 4) else ''}")
    stop = min(dur, end_speech + a.tail)
    keep.append((cur, stop))
    print(f"tail: speech ends {end_speech:.2f}s -> stop {stop:.2f}s (was {dur:.2f}s)")
    tmp = tempfile.mkdtemp(prefix="pausetrim_")
    parts = []
    for n, (t0, t1) in enumerate(keep):
        p = os.path.join(tmp, f"p{n}.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.4f}", "-to", f"{t1:.4f}", "-i", a.src, "-c:v", "libx264",
                        "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", p], check=True)
        parts.append(p)
    if len(parts) == 1:
        os.replace(parts[0], a.dst)
    else:
        xf = a.xfade / fps
        inputs, fc, prev_v, prev_a, acc = [], [], "[0:v]", "[0:a]", 0.0
        for n, p in enumerate(parts):
            inputs += ["-i", p]
        acc = float(run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", parts[0]).stdout)
        for n in range(1, len(parts)):
            off = acc - xf
            fc.append(f"{prev_v}[{n}:v]xfade=transition=fade:duration={xf:.4f}:offset={off:.4f}[v{n}]")
            fc.append(f"{prev_a}[{n}:a]acrossfade=d={xf:.4f}[a{n}]")
            prev_v, prev_a = f"[v{n}]", f"[a{n}]"
            acc = off + float(run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", parts[n]).stdout)
        subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", prev_v, "-map", prev_a,
                        "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", a.dst], check=True)
    out = float(run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.dst).stdout)
    print(f"{dur:.2f}s -> {out:.2f}s  {a.dst}")


if __name__ == "__main__":
    main()
