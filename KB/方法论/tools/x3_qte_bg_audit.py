"""QTE 拼片逐段体检：背景是否越来越亮/发灰 + 人物/镜头是否有细碎抖动。

用法：python x3_qte_bg_audit.py <plan.json> [--ref 段号=0]
- 背景区：画面左上、右上两块（默认 x<130 或 x>590，且 y<520，720x1280 坐标），尽量避开人物。
- 每段报：背景 p5(暗部) / p50 / p95(高光) / 对比度(p95-p5) / 饱和度，与基准段（默认第 0 段 t01）的差。
- 抖动：背景区相邻帧相位相关位移，减去 9 帧滑动平均（=慢速运镜），剩下的高频残差 RMS（像素）。>0.35 记 JITTER。
为什么（2026-11-11）：用户看星璃 60s 完整版「视频越做背景越亮」「人的动作有不自觉的抖动」。整体 YAVG 看不出（背景 Y 在 60~67 来回），
要看暗部是否被抬、对比度/饱和度是否下降、高频抖动残差。
"""
import json
import subprocess
import sys

import numpy as np


def frames(p, step=1):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-an", "-vf", "scale=360:640,format=rgb24", "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    n = len(raw) // (360 * 640 * 3)
    return np.frombuffer(raw[: n * 360 * 640 * 3], np.uint8).reshape(n, 640, 360, 3)[::step]


def bgmask():
    m = np.zeros((640, 360), bool)
    m[:260, :65] = True
    m[:260, 295:] = True
    return m


def stats(F, m):
    px = F[:, m].reshape(-1, 3).astype(np.float32)
    y = px @ np.array([0.299, 0.587, 0.114], np.float32)
    mx, mn = px.max(1), px.min(1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
    p5, p50, p95 = np.percentile(y, [5, 50, 95])
    return dict(p5=p5, p50=p50, p95=p95, con=p95 - p5, sat=float(sat.mean()))


def jitter(F, m):
    g = F.astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)
    ys, xs = np.where(m)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    sh = []
    win = np.hanning(y1 - y0)[:, None] * np.hanning(x1 - x0)[None, :]
    for i in range(1, len(g)):
        a = (g[i - 1, y0:y1, x0:x1] - g[i - 1, y0:y1, x0:x1].mean()) * win
        b = (g[i, y0:y1, x0:x1] - g[i, y0:y1, x0:x1].mean()) * win
        R = np.fft.fft2(a) * np.conj(np.fft.fft2(b))
        r = np.fft.ifft2(R / (np.abs(R) + 1e-6)).real
        dy, dx = np.unravel_index(np.argmax(r), r.shape)
        if dy > r.shape[0] // 2: dy -= r.shape[0]
        if dx > r.shape[1] // 2: dx -= r.shape[1]
        sh.append((dx, dy))
    s = np.cumsum(np.array(sh, np.float32), 0)
    if len(s) < 10:
        return 0.0
    k = 9
    pad = np.pad(s, ((k // 2, k // 2), (0, 0)), mode="edge")
    smooth = np.stack([np.convolve(pad[:, c], np.ones(k) / k, "valid") for c in range(2)], 1)
    return float(np.sqrt(((s - smooth) ** 2).sum(1).mean()))


def main():
    plan = json.load(open(sys.argv[1], encoding="utf-8"))
    ref = int(sys.argv[sys.argv.index("--ref") + 1]) if "--ref" in sys.argv else 0
    m = bgmask()
    rows = []
    for s in plan["segments"]:
        F = frames(s["video"])
        rows.append((s["video"].split("/")[-1], stats(F[::4], m), jitter(F, m)))
    r0 = rows[ref][1]
    print(f"{'segment':40s} {'p5':>5} {'p50':>5} {'p95':>5} {'con':>5} {'sat':>5} | d_p5 d_con d_sat | jitter")
    for name, st, j in rows:
        print(f"{name[:40]:40s} {st['p5']:5.1f} {st['p50']:5.1f} {st['p95']:5.1f} {st['con']:5.1f} {st['sat']:5.2f} | "
              f"{st['p5']-r0['p5']:+5.1f} {st['con']-r0['con']:+5.1f} {st['sat']-r0['sat']:+.2f} | {j:.2f}{'  JITTER' if j > 0.35 else ''}")


if __name__ == "__main__":
    main()
