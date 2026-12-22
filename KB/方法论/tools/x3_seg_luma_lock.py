"""把一段视频每帧的平均亮度（YAVG）锁到目标值，消除生成模型的「开头渐亮 / 渐暗漂移」，保留音轨。

用法：python x3_seg_luma_lock.py <in.mp4> <out.mp4> <目标YAVG|ref:参考图.png> [--ramp-from Y0 --ramp-frames N]
- 目标可直接给数值，也可给 ref:图片（取该图的 YAVG，例如上一段的真实末帧）。
- --ramp-from：开头 N 帧从 Y0 线性过渡到目标（让切点前后亮度连续），默认不用。
做法：逐帧算 Y 均值，整帧 RGB 乘 gain＝目标/当前（限制在 0.85~1.15），逐帧流式处理不占内存。

为什么（2026-11-10）：实测 OmniHuman（video_avatar）说话片前 ~8 帧会自己渐亮 3–4 个 YAVG（76→79.6），
kling 首尾帧接段则缓慢变暗（73.4→71.5）；切点处 0.2 秒跳 ~6，用户对「突然变色」非常敏感。
整条链路先锁亮度再拼，切点前后差 <2。配合 x3_seg_colormatch.py（管色相/通道）使用。
"""
import subprocess
import sys

import numpy as np
from PIL import Image


def yavg_img(p):
    a = np.asarray(Image.open(p).convert("RGB"), dtype=np.float32)
    return float((a @ np.array([0.299, 0.587, 0.114], np.float32)).mean())


def main():
    src, dst, tgt = sys.argv[1:4]
    target = yavg_img(tgt[4:]) if tgt.startswith("ref:") else float(tgt)
    ramp_from, ramp_n = None, 0
    if "--ramp-from" in sys.argv:
        ramp_from = float(sys.argv[sys.argv.index("--ramp-from") + 1])
        ramp_n = int(sys.argv[sys.argv.index("--ramp-frames") + 1])
    w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height",
                                    "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip().split(","))
    fps = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=r_frame_rate",
                          "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip()
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", fps,
                            "-i", "-", "-i", src, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "16",
                            "-pix_fmt", "yuv420p", "-c:a", "copy", dst], stdin=subprocess.PIPE)
    n, before, after = 0, [], []
    size = w * h * 3
    while True:
        buf = dec.stdout.read(size)
        if len(buf) < size:
            break
        f = np.frombuffer(buf, np.uint8).reshape(h, w, 3).astype(np.float32)
        y = float((f @ np.array([0.299, 0.587, 0.114], np.float32)).mean())
        t = target if ramp_from is None or n >= ramp_n else ramp_from + (target - ramp_from) * n / max(1, ramp_n)
        g = min(1.15, max(0.85, t / max(y, 1e-3)))
        out = np.clip(f * g, 0, 255).astype(np.uint8)
        enc.stdin.write(out.tobytes())
        before.append(y)
        after.append(float((out.astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)).mean()))
        n += 1
    enc.stdin.close()
    enc.wait()
    dec.wait()
    print(f"frames {n} target {target:.2f}  before {min(before):.1f}~{max(before):.1f}  after {min(after):.1f}~{max(after):.1f}  "
          f"first {after[0]:.1f} last {after[-1]:.1f} -> {dst}")


if __name__ == "__main__":
    main()
