"""段视频（或首帧图）对上一段真实末帧做逐通道校色：只调颜色，不动内容。

用法：
  python x3_seg_colormatch.py video <参考末帧.png> <待校.mp4> <输出.mp4>   # 以待校视频第 0 帧算参数，整段套用
  python x3_seg_colormatch.py image <参考末帧.png> <待校.png> <输出.png>
做法：在两帧上逐 R/G/B 通道算均值与标准差，线性映射 out=(x-μ_src)/σ_src*σ_ref+μ_ref，
用 ffmpeg lutrgb 整段套用（保留音轨）。打印校前/校后与参考帧的平均绝对差。

为什么（2026-11-10）：EDIT 改过表情的首帧（gpt 图生图）整体偏色/亮度会变，生成的说话片跟着偏，
用户一眼看出「第二段色调变了」（a01→t02 接缝 MAD 6.8）。规则：凡 EDIT 过的首帧，先对上一段末帧校色再生成；
已出的片子用本工具 video 模式补救。
"""
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image


def stats(img):
    a = np.asarray(img.convert("RGB"), dtype=np.float64)
    return a.reshape(-1, 3).mean(0), a.reshape(-1, 3).std(0) + 1e-6


def mad(a, b):
    a = np.asarray(a.convert("L").resize((360, 640)), dtype=np.float64)
    b = np.asarray(b.convert("L").resize((360, 640)), dtype=np.float64)
    return float(np.abs(a - b).mean())


def first_frame(video):
    p = os.path.join(tempfile.mkdtemp(), "f0.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-frames:v", "1", p], check=True)
    return Image.open(p)


def main():
    mode, ref_p, src_p, out_p = sys.argv[1:5]
    ref = Image.open(ref_p).convert("RGB")
    src = first_frame(src_p) if mode == "video" else Image.open(src_p).convert("RGB")
    src = src.resize(ref.size)
    m1, s1 = stats(src)
    m2, s2 = stats(ref)
    k = s2 / s1
    exprs = [f"clip((val-{m1[i]:.3f})*{k[i]:.4f}+{m2[i]:.3f},0,255)" for i in range(3)]
    print("before MAD", round(mad(src, ref), 2), "gain", np.round(k, 3), "shift", np.round(m2 - m1, 2))
    lut = f"lutrgb=r='{exprs[0]}':g='{exprs[1]}':b='{exprs[2]}'"
    if mode == "video":
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src_p, "-vf", lut + ",format=yuv420p", "-c:v", "libx264",
                        "-crf", "16", "-c:a", "copy", out_p], check=True)
        print("after  MAD", round(mad(first_frame(out_p).resize(ref.size), ref), 2), "->", out_p)
    else:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src_p, "-vf", lut, out_p], check=True)
        print("after  MAD", round(mad(Image.open(out_p).resize(ref.size), ref), 2), "->", out_p)


if __name__ == "__main__":
    main()
