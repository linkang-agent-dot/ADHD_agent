# -*- coding: utf-8 -*-
r"""展示 SBS 源片去「侧边白雾块」：把指定区域内偏白、低饱和的团块涂回幕布色，再交给 x3_sbs_keyer_v2.py 抠像。

为什么有它（2026-10-14 星璃至尊展示 SBS）：尾帧透明主稿是白底立绘 remove_background 抠的，袍摆金雾边缘残留一块乳白，
seedance 把它当成实物画进整支视频；keyer v2 的 --white-key-from 只吃「纯白无色」，乳白雾块漏网。
脚下法阵的白芯也是白色，所以不能全图去白，只在人物两侧的指定竖带 + 高度范围里处理。

用法: python x3_sbs_kill_side_blobs.py <源片.mp4> <输出.mp4> [--y 0.55,0.85] [--x-edge 0.2] [--from-sec 3] [--v 190] [--s 60]
  --y      处理的高度范围（占画高比例）
  --x-edge 左右各多宽的竖带（占画宽比例）；中间人物区不动
  --from-sec 从第几秒起处理（变身前的帧不动）
"""
import argparse, os, subprocess, sys
import cv2
import numpy as np

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
FF = r"C:\x3-project\client\Tools\VideoTools\ffmpeg\ffmpeg.exe"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("dst")
    ap.add_argument("--y", default="0.55,0.85"); ap.add_argument("--x-edge", type=float, default=0.2)
    ap.add_argument("--from-sec", type=float, default=3.0)
    ap.add_argument("--v", type=int, default=190); ap.add_argument("--s", type=int, default=60)
    a = ap.parse_args()
    y0f, y1f = [float(v) for v in a.y.split(",")]
    c = cv2.VideoCapture(a.src); fps = c.get(5) or 24; W = int(c.get(3)); H = int(c.get(4))
    ok, f0 = c.read(); k = 24
    K = np.concatenate([f0[:k, :k], f0[:k, -k:]]).reshape(-1, 3).mean(0).astype(np.uint8)
    c.set(1, 0)
    band = np.zeros((H, W), bool); y0, y1 = int(y0f * H), int(y1f * H); xe = int(a.x_edge * W)
    band[y0:y1, :xe] = True; band[y0:y1, W - xe:] = True
    p = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                          "-an", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", a.dst], stdin=subprocess.PIPE)
    n = 0; hit = 0
    while True:
        ok, f = c.read()
        if not ok:
            break
        if n / fps >= a.from_sec:
            hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
            m = ((hsv[..., 2] > a.v) & (hsv[..., 1] < a.s) & band).astype(np.uint8)
            m = cv2.dilate(m, np.ones((9, 9), np.uint8)) & band.astype(np.uint8)
            weak = (hsv[..., 1] < 90)          # 只涂低饱和像素，金色袍边不动
            sel = (m > 0) & weak
            f[sel] = K; hit += int(sel.sum() > 0)
        p.stdin.write(f.tobytes()); n += 1
    p.stdin.close(); p.wait()
    print(f"{n} 帧，处理了 {hit} 帧 → {a.dst}")


if __name__ == "__main__":
    main()
