# -*- coding: utf-8 -*-
"""把一句配音按句内停顿切成短语（去掉首尾和中间静音），每个短语单独存 wav，并打印各短语时长。

用法：python x3_voice_split_phrases.py <in.wav> <out前缀> [静音阈值dB=-38] [最短停顿秒=0.25]
输出：<out前缀>_p1.wav、_p2.wav …（每段前后各留 0.04s）

为什么（2026-11-11）：互动视频「一条成片」里口型是 Seedance 按它自己的人声生成的；换豆包克隆配音又不做后期对口型时，
要把豆包句子按短语贴到原片的说话时间窗上（x3_onepiece_build.py 的 voice.clips：at=窗口起点，fit=窗口长度）。
豆包会把「……」演成 2~3 秒长停顿，整句直接贴会和口型错开，所以先切短语。
"""
import subprocess
import sys

import numpy as np

SR = 48000


def main():
    src, prefix = sys.argv[1], sys.argv[2]
    th = float(sys.argv[3]) if len(sys.argv) > 3 else -38.0
    gap = float(sys.argv[4]) if len(sys.argv) > 4 else 0.25
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32)
    w = int(SR * 0.02)
    db = np.array([20 * np.log10(np.sqrt((a[i:i + w] ** 2).mean()) + 1e-9) for i in range(0, len(a) - w, w)])
    on = db > th
    segs, start, quiet = [], None, 0
    for i, v in enumerate(on):
        if v:
            if start is None:
                start = i
            quiet = 0
        elif start is not None:
            quiet += 1
            if quiet * 0.02 >= gap:
                segs.append((start, i - quiet + 1))
                start, quiet = None, 0
    if start is not None:
        segs.append((start, len(on)))
    segs = [(s, e) for s, e in segs if (e - s) * 0.02 >= 0.12]
    for k, (s, e) in enumerate(segs, 1):
        t0, t1 = max(0, s * 0.02 - 0.04), e * 0.02 + 0.04
        out = f"{prefix}_p{k}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-ss", f"{t0:.3f}", "-to", f"{t1:.3f}", "-ar", str(SR), "-ac", "2", out], check=True)
        print(f"p{k}  {t0:.2f}-{t1:.2f}  dur {t1 - t0:.2f}s  -> {out}")


if __name__ == "__main__":
    main()
