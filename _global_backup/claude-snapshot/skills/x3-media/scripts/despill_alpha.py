#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
despill_alpha.py — 已有 alpha 的绿幕产物：去边缘绿溢(despill) + RGB 边缘扩散(alpha bleed)

用在什么时候
------------
走「绿幕实底生图 → grfal remove_background」这条透明化主线时，remove_background 给的 **alpha 是好的**
（软边、抗锯齿），但它**不动 RGB**：半透明边缘像素的颜色仍然是被绿幕污染过的，完全透明区的 RGB 也还是绿。
后果：游戏里做 alpha 混合 / mipmap / 双线性缩放时，那圈半透明像素会把绿色拉出来 —— **绿边**。
verify_transparency 只看 alpha，**抓不到这个问题**，必须单独做一步。

和 chroma_key.py 的分工
-----------------------
- `chroma_key.py`：从**没有 alpha** 的纯绿图重新抠，输出硬 alpha(0/255)。适合精细拆图第④步。
- 本脚本：**保留已有的软 alpha**，只修 RGB。remove_background 之后用这个，别用 chroma_key 覆盖好 alpha。

做两件事
--------
1. **despill**：对所有 alpha>0 的像素，把异常偏高的 G 压到 max(R,B) 附近（可用 --strength 调）。
2. **bleed**：把不透明主体的颜色向透明区外扩 N 圈（--bleed，默认 8），
   让缩放/mipmap 采样到边界外时拿到的是主体色而不是绿/黑。

用法
----
  python despill_alpha.py --in frame.png --out frame_clean.png
  python despill_alpha.py --in a.png --out b.png --strength 1.0 --bleed 12
  python despill_alpha.py --in a.png --out b.png --report-only     # 只体检不写文件

退出码：0 正常；1 输入无 alpha 通道（先去抠图）。
"""
from __future__ import annotations
import argparse, sys
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
import numpy as np
from PIL import Image


def _edge_stats(rgb, al):
    """半透明边缘的绿超出量：G - (R+B)/2，越大越危险。"""
    edge = (al > 10) & (al < 245)
    n = int(edge.sum())
    if n == 0:
        return n, 0.0, (0.0, 0.0, 0.0)
    r = float(rgb[..., 0][edge].mean())
    g = float(rgb[..., 1][edge].mean())
    b = float(rgb[..., 2][edge].mean())
    return n, g - (r + b) / 2.0, (r, g, b)


def despill(rgb, al, strength=1.0):
    """把 alpha>0 区域里异常偏高的 G 压向 max(R,B)。strength=1 完全压平，0.5 压一半。"""
    out = rgb.astype(np.float32).copy()
    R, G, B = out[..., 0], out[..., 1], out[..., 2]
    cap = np.maximum(R, B)
    over = (al > 0) & (G > cap)
    G_new = np.where(over, G + (cap - G) * float(strength), G)
    out[..., 1] = G_new
    return out


def bleed(rgb, al, rounds=8):
    """把不透明像素的颜色向透明区外扩 rounds 圈（4 邻域迭代平均）。"""
    out = rgb.astype(np.float32).copy()
    known = (al > 0)
    for _ in range(int(rounds)):
        if known.all():
            break
        acc = np.zeros_like(out)
        cnt = np.zeros(out.shape[:2], dtype=np.float32)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            sh = np.roll(out, (dy, dx), axis=(0, 1))
            sk = np.roll(known, (dy, dx), axis=(0, 1)).astype(np.float32)
            acc += sh * sk[..., None]
            cnt += sk
        fill = (~known) & (cnt > 0)
        safe = np.where(cnt[..., None] > 0, cnt[..., None], 1.0)
        out = np.where(fill[..., None], acc / safe, out)
        known = known | fill
    return out


def main():
    ap = argparse.ArgumentParser(description="去边缘绿溢 + RGB 边缘扩散（保留已有 alpha）")
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out")
    ap.add_argument("--strength", type=float, default=1.0, help="despill 强度 0~1，默认 1")
    ap.add_argument("--bleed", type=int, default=8, help="RGB 外扩圈数，默认 8；0 = 不外扩")
    ap.add_argument("--report-only", action="store_true", help="只体检，不写输出")
    a = ap.parse_args()

    im = Image.open(a.inp)
    if im.mode != "RGBA":
        print("[despill] 输入没有 alpha 通道（mode=%s）——先去抠图再跑本脚本" % im.mode)
        return 1
    arr = np.array(im)
    rgb, al = arr[..., :3], arr[..., 3]

    n, over_before, mean_before = _edge_stats(rgb, al)
    print("[despill] 半透明边缘像素 %d 个 · 绿超出量 %.1f · 边缘均值 R%.0f G%.0f B%.0f"
          % (n, over_before, *mean_before))
    if a.report_only:
        print("[despill] --report-only：未写出文件。判据：绿超出量 >30 建议修，>80 必修。")
        return 0
    if not a.out:
        ap.error("缺 --out（或加 --report-only 只体检）")

    rgb2 = despill(rgb, al, a.strength)
    if a.bleed > 0:
        rgb2 = bleed(rgb2, al, a.bleed)
    out = np.dstack([np.clip(rgb2, 0, 255), al]).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(a.out)

    n2, over_after, mean_after = _edge_stats(out[..., :3], al)
    print("[despill] 修后绿超出量 %.1f · 边缘均值 R%.0f G%.0f B%.0f" % (over_after, *mean_after))
    print("[despill] alpha 未改动（透明占比 %.1f%%）· 已写出 %s" % ((al == 0).mean() * 100, a.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
