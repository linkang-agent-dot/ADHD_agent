# -*- coding: utf-8 -*-
"""成片色调审计：接缝前后各 1 帧的 Lab 色差 + 各段中段相对参考段的色偏。
用法：python color_audit.py <成片.mp4> [参考段名=T1] [--csv out.csv]   （读同名 .json 的 starts）
指标：ΔE_ab = 两帧 Lab 均值之差的欧氏距离（≈「整体色调」差，不受内容细节影响）；ΔL 单列（亮度）、Δab 单列（色相/白平衡）。
阈值：接缝 Δab ≤ 3（约可察觉差）；段对参考的 Δab 仅作参考（特写/远景内容不同会天然有差）。
"""
import json, subprocess, sys
import numpy as np
from PIL import Image, ImageCms

SRGB = ImageCms.createProfile("sRGB"); LAB = ImageCms.createProfile("LAB")
TF = ImageCms.buildTransformFromOpenProfiles(SRGB, LAB, "RGB", "LAB")


def frame(f, t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, t):.3f}", "-i", f, "-frames:v", "1", "-vf", "scale=180:320",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return Image.frombytes("RGB", (180, 320), raw)


def lab(im):
    u = np.asarray(ImageCms.applyTransform(im, TF), np.uint8)
    ab = u[..., 1:].view(np.int8).astype(np.float64)          # ☠PIL LAB 的 a/b 是有符号字节
    return np.array([u[..., 0].mean() * 100 / 255, ab[..., 0].mean(), ab[..., 1].mean()])


def audit(f, ref="T1"):
    m = json.load(open(f + ".json", encoding="utf-8"))
    st = m["starts"]; names = list(st); total = m["total"]
    ends = {n: (st[names[i + 1]] if i + 1 < len(names) else total) for i, n in enumerate(names)}
    rows = []
    for i in range(1, len(names)):
        a, b = names[i - 1], names[i]; t = st[b]
        la, lb = lab(frame(f, t - 0.06)), lab(frame(f, t + 0.06))
        d = lb - la
        rows.append({"seam": f"{a}→{b}", "t": round(t, 2), "dL": round(float(d[0]), 2), "dab": round(float(np.hypot(d[1], d[2])), 2)})
    r = lab(frame(f, (st[ref] + ends[ref]) / 2))
    segs = []
    for n in names:
        l = lab(frame(f, (st[n] + ends[n]) / 2)); d = l - r
        segs.append({"seg": n, "L": round(l[0], 1), "a": round(l[1], 1), "b": round(l[2], 1), "dab_vs_ref": round(float(np.hypot(d[1], d[2])), 2)})
    return rows, segs


if __name__ == "__main__":
    rows, segs = audit(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else "T1")
    for r in rows: print("SEAM", r)
    for s in segs: print("SEG ", s)
