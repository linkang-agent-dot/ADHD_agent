"""QTE 互动片段接缝机检（帧间差），用于说话片 / 接段 / 等待循环 / 动作片之间的衔接验收。

用法：
  python x3_qte_seam_check.py seam <前一段.mp4> <后一段.mp4>          # 前段末帧 vs 后段首帧
  python x3_qte_seam_check.py anchor <视频.mp4> <锚点.png> [first|last]  # 视频首/末帧 vs 锚点图
  python x3_qte_seam_check.py loop <等待循环.mp4>                        # 循环首尾帧
  python x3_qte_seam_check.py jumps <视频.mp4> [阈值倍数=3]              # 段内逐帧差突跳

判据（灰度 0-255，按 360px 宽缩小后计算的平均绝对差 MAD）：
  接缝/循环/锚点 MAD < 4 = 通过；4-8 = 肉眼复看；> 8 = 不通过（会看到跳变）。
  段内突跳：某相邻帧差 > 中位数 × 阈值倍数 且 > 6 即报，列出时间点。
需要 ffmpeg 在 PATH、Pillow、numpy。为什么要机检：硬切能掩盖接缝，肉眼看整片容易漏（64 曾因此作废 5 段引手）。
"""
import subprocess
import sys
import tempfile
import os

import numpy as np
from PIL import Image

W = 360


def frames(path):
    """解码全部帧为灰度小图数组列表。"""
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
                            "stream=width,height", "-of", "csv=p=0", path], capture_output=True, text=True)
    w, h = map(int, probe.stdout.strip().split(","))
    hh = int(h * W / w) // 2 * 2
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={W}:{hh},format=gray",
                          "-f", "rawvideo", "-"], capture_output=True).stdout
    n = len(raw) // (W * hh)
    return [np.frombuffer(raw[i * W * hh:(i + 1) * W * hh], dtype=np.uint8).reshape(hh, W).astype(np.float32)
            for i in range(n)], hh


def img(path, hh):
    return np.asarray(Image.open(path).convert("L").resize((W, hh), Image.LANCZOS), dtype=np.float32)


def mad(a, b):
    return float(np.mean(np.abs(a - b)))


def verdict(v):
    return "PASS" if v < 4 else ("REVIEW" if v < 8 else "FAIL")


def main():
    mode = sys.argv[1]
    if mode == "seam":
        a, _ = frames(sys.argv[2])
        b, _ = frames(sys.argv[3])
        v = mad(a[-1], b[0])
        print(f"seam MAD={v:.2f} {verdict(v)}  (prev_frames={len(a)}, next_frames={len(b)})")
    elif mode == "anchor":
        f, hh = frames(sys.argv[2])
        which = sys.argv[4] if len(sys.argv) > 4 else "last"
        v = mad(f[-1] if which == "last" else f[0], img(sys.argv[3], hh))
        print(f"anchor({which}) MAD={v:.2f} {verdict(v)}")
    elif mode == "loop":
        f, _ = frames(sys.argv[2])
        v = mad(f[-1], f[0])
        step = np.median([mad(f[i], f[i + 1]) for i in range(len(f) - 1)])
        print(f"loop first-vs-last MAD={v:.2f} {verdict(v)}  (median step={step:.2f})")
    elif mode == "jumps":
        f, _ = frames(sys.argv[2])
        k = float(sys.argv[3]) if len(sys.argv) > 3 else 3.0
        d = [mad(f[i], f[i + 1]) for i in range(len(f) - 1)]
        med = float(np.median(d))
        hits = [(i, x) for i, x in enumerate(d) if x > med * k and x > 6]
        print(f"frames={len(f)} median step={med:.2f} max step={max(d):.2f} @ frame {int(np.argmax(d))}")
        for i, x in hits:
            print(f"  JUMP frame {i}->{i + 1} ({(i + 1) / 24:.2f}s @24fps) MAD={x:.2f}")
        print("PASS" if not hits else "FAIL")
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
