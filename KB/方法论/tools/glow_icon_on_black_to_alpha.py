"""黑底柔光单色图标 → 透明 PNG（GRFal gpt 出「纯色剪影」常给黑底 + 外发光，而不是绿幕）。

做法（确定性、不调 GRFal）：
1. 透明度 = 像素亮度 / 目标色亮度（黑底上的单色发光图，亮度就是覆盖度），RGB 统一刷成目标色 —— 发光软边自然保留，没有绿边 / 黑边。
2. 补洞：gpt 常在剪影中间留一块黑洞（手掌心、身体中间）。从画布外缘做连通填充，
   外缘连不到的暗区 = 被剪影包住的洞，透明度填满。--no-fill-holes 关掉（剪影本来就该镂空时）。
3. 裁到内容外接框，等比缩放居中放进 size×size，四周留 pad 像素透明边。

用法：
  python glow_icon_on_black_to_alpha.py <in.png> <out.png> --color 255,255,255 [--size 256] [--pad 8]
  python glow_icon_on_black_to_alpha.py lips_raw.png lips.png --color 255,90,140
来源：2026-11-12 X3 福箱互动预览 QTE 圈内图标（手掌 / 拥抱 / 唇印）。
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--color", default="255,255,255", help="目标色 R,G,B")
    ap.add_argument("--size", type=int, default=256)
    ap.add_argument("--pad", type=int, default=8)
    ap.add_argument("--hole-threshold", type=float, default=0.35, help="低于这个透明度算暗区（判洞用）")
    ap.add_argument("--no-fill-holes", action="store_true")
    ap.add_argument("--bbox-threshold", type=float, default=0.12, help="透明度高于它才算内容（裁外接框用；太低会把淡发光算进去）")
    a = ap.parse_args()

    color = np.array([int(v) for v in a.color.split(",")], dtype=np.float32)
    rgb = np.asarray(Image.open(a.src).convert("RGB"), dtype=np.float32)

    # 亮度按 Rec.601；目标色亮度做分母，保证主体实心处 alpha≈1
    lum = rgb @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    target = float(color @ np.array([0.299, 0.587, 0.114], dtype=np.float32))
    alpha = np.clip(lum / max(target, 1.0), 0.0, 1.0)

    # 去掉画布边缘的杂色（gpt 偶尔在四角留绿 / 灰块）：与外缘连通、且明显不是目标色相的像素清零
    if not a.no_fill_holes:
        dark = alpha < a.hole_threshold
        labels, _ = ndimage.label(dark)
        edge_labels = set(np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]])))
        holes = dark & ~np.isin(labels, list(edge_labels))
        # 洞边有一圈从暗到亮的过渡像素，只填阈值以下会留暗环：把洞往外扩约 1.5% 画布再填满（扩进的是剪影本体，本来就≈1）
        grow = max(2, int(round(min(alpha.shape) * 0.015)))
        holes = ndimage.binary_dilation(holes, iterations=grow) if holes.any() else holes
        alpha[holes] = 1.0
        filled = int(holes.sum())
    else:
        filled = 0

    ys, xs = np.where(alpha > a.bbox_threshold)
    if len(xs) == 0:
        raise SystemExit("图里没有内容")
    crop = alpha[ys.min():ys.max() + 1, xs.min():xs.max() + 1]

    inner = a.size - 2 * a.pad
    h, w = crop.shape
    scale = inner / max(h, w)
    nw, nh = max(1, round(w * scale)), max(1, round(h * scale))
    a_img = Image.fromarray((crop * 255).astype(np.uint8), "L").resize((nw, nh), Image.LANCZOS)

    out = Image.new("RGBA", (a.size, a.size), (int(color[0]), int(color[1]), int(color[2]), 0))
    layer = Image.new("RGBA", (nw, nh), (int(color[0]), int(color[1]), int(color[2]), 255))
    layer.putalpha(a_img)
    out.alpha_composite(layer, ((a.size - nw) // 2, (a.size - nh) // 2))
    out.save(a.dst)
    print(f"ok {a.dst} content={w}x{h} -> {nw}x{nh} holes_filled_px={filled}")


if __name__ == "__main__":
    main()
