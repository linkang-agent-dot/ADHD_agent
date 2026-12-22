# -*- coding: utf-8 -*-
"""纪念卡卡面 → 灰度深度图（深度视差用的 AI 初稿，美术再人工修）。
- 模型：MiDaS DPT_Hybrid（torch.hub intel-isl/MiDaS，首次自动下载 ~470MB 到 ~/.cache/torch/hub；依赖 timm）。
- 输出约定（和 Shader 对齐）：8bit 灰度，越亮越近；卡面自带金框区域统一涂成「焦平面灰」FOCUS，
  使视差时卡框不动（框在焦平面上，位移为 0）。框宽/角花尺寸按 680×1024 现役纪念卡实测。
- 只读卡面，不改 client。
用法：python -X utf8 make_depth_map.py <face1.png> <out_depth.png> [--width 340]
"""
import argparse, time
import numpy as np
from PIL import Image, ImageFilter

FOCUS = 0.55          # 焦平面（与 Shader 的 focus 一致）
BORDER = 0.026        # 金框宽 ≈ 18/680
CORNER = 0.11         # 四角角花 ≈ 75/680


def frame_mask(w, h):
    m = np.zeros((h, w), np.float32)
    b = int(round(BORDER * w)); c = int(round(CORNER * w))
    m[:b, :] = 1; m[-b:, :] = 1; m[:, :b] = 1; m[:, -b:] = 1
    for ys in (slice(0, c), slice(h - c, h)):
        for xs in (slice(0, c), slice(w - c, w)):
            m[ys, xs] = 1
    # 上下中央宝石 + 左右中部宝石
    g = int(round(0.06 * w))
    m[:g, w // 2 - g:w // 2 + g] = 1; m[-g:, w // 2 - g:w // 2 + g] = 1
    m[h // 2 - g:h // 2 + g, :g] = 1; m[h // 2 - g:h // 2 + g, -g:] = 1
    img = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(max(2, b // 3)))
    return np.asarray(img).astype(np.float32) / 255.0


def estimate(path):
    import torch
    model = torch.hub.load("intel-isl/MiDaS", "DPT_Hybrid", trust_repo=True).eval()
    tf = torch.hub.load("intel-isl/MiDaS", "transforms", trust_repo=True).dpt_transform
    rgb = np.asarray(Image.open(path).convert("RGB"))
    with torch.no_grad():
        pred = model(tf(rgb))
        pred = torch.nn.functional.interpolate(pred.unsqueeze(1), size=rgb.shape[:2], mode="bicubic", align_corners=False).squeeze()
    d = pred.cpu().numpy().astype(np.float32)
    lo, hi = np.percentile(d, 2), np.percentile(d, 98)
    return np.clip((d - lo) / (hi - lo + 1e-6), 0, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("face"); ap.add_argument("out"); ap.add_argument("--width", type=int, default=340)
    a = ap.parse_args()
    t0 = time.time()
    d = estimate(a.face)
    h, w = d.shape
    m = frame_mask(w, h)
    d = d * (1 - m) + FOCUS * m
    out = Image.fromarray((d * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    nw = a.width; nh = int(round(h * nw / w))
    out = out.resize((nw, nh), Image.LANCZOS)
    out.save(a.out, optimize=True)
    # 同时导出框遮罩（G 通道用；Unity 正式版可改为独立边框 Image）
    Image.fromarray((m * 255).astype(np.uint8)).resize((nw, nh), Image.LANCZOS).save(a.out.replace(".png", "_framemask.png"), optimize=True)
    print(f"OK {a.out} {nw}x{nh} 用时 {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
