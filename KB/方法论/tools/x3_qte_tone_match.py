"""整片影调回拉：把每帧的暗部/中间调/高光（Y 的 p5/p50/p95）按比例拉回基准帧（t01），时间上平滑，不会在段间跳。

用法：python x3_qte_tone_match.py <in.mp4> <out.mp4> <基准图.png> [--strength 0.7] [--win 48] [--mid-strength 0.5]
- 逐帧算 p5/p50/p95，前后 ±win/2 帧滑动平均；目标 = 当前 + strength×(基准-当前)，中间调单独用 mid-strength
  （人物推近时皮肤占比变大，中间调本来就该高一点，只回拉一半）。
- 用分段线性曲线（0→0, p5→t5, p50→t50, p95→t95, 255→255）做 LUT，三个通道同一条曲线，流式处理、保留音轨。
为什么（2026-11-11）：用户看星璃 60s 完整版「视频越做越亮」——后半段中间调被抬（p50 47→74）、高光被压（p95 165→142），
画面发灰发雾。逐段对齐会在段间跳，所以对成片整体做连续回拉。
"""
import argparse
import subprocess

import numpy as np
from PIL import Image

W = np.array([0.299, 0.587, 0.114], np.float32)


def q(y):
    return np.percentile(y, [5, 50, 95])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("dst"); ap.add_argument("ref")
    ap.add_argument("--strength", type=float, default=0.7)
    ap.add_argument("--mid-strength", type=float, default=0.5)
    ap.add_argument("--win", type=int, default=48)
    a = ap.parse_args()
    ref = q(np.asarray(Image.open(a.ref).convert("RGB").resize((180, 320)), np.float32) @ W)
    w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height",
                                    "-of", "csv=p=0", a.src], capture_output=True, text=True).stdout.strip().split(","))
    fps = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0",
                          a.src], capture_output=True, text=True).stdout.strip()
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", a.src, "-an", "-vf", "scale=180:320,format=rgb24", "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    S = np.frombuffer(raw, np.uint8).reshape(-1, 320, 180, 3).astype(np.float32) @ W
    Q = np.array([q(s) for s in S])
    k = a.win
    pad = np.pad(Q, ((k // 2, k // 2), (0, 0)), mode="edge")
    Qs = np.stack([np.convolve(pad[:, c], np.ones(k + 1) / (k + 1), "valid")[: len(Q)] for c in range(3)], 1)
    st = np.array([a.strength, a.mid_strength, a.strength])
    T = Qs + st * (ref - Qs)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", fps, "-i", "-",
                            "-i", a.src, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p",
                            "-c:a", "copy", a.dst], stdin=subprocess.PIPE)
    x = np.arange(256, dtype=np.float32)
    n = 0
    while True:
        buf = dec.stdout.read(w * h * 3)
        if len(buf) < w * h * 3:
            break
        i = min(n, len(Qs) - 1)
        xs = [0, *Qs[i], 255]
        ys = [0, *np.clip(T[i], 1, 254), 255]
        order = np.argsort(xs)
        lut = np.clip(np.interp(x, np.array(xs)[order], np.array(ys)[order]), 0, 255).astype(np.uint8)
        f = np.frombuffer(buf, np.uint8).reshape(h, w, 3)
        enc.stdin.write(lut[f].tobytes())
        n += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    print(f"frames {n}  ref p5/p50/p95 {ref.round(1)}  start {Qs[0].round(1)}  end {Qs[-1].round(1)} -> target end {T[-1].round(1)}")


if __name__ == "__main__":
    main()
