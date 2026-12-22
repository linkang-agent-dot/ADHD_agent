"""给不贴边的俱乐部互动边框（img_heroclub_*_interact_frame_bg）补实心边带，照夜玫瑰 104203 的结构：
深色实心底贴满画布四边、原边框画在上面；原图像素一个不动、不拉伸、不裁边。

做法：
1. 按边框 alpha 自动找「内框矩形」——四条边各 ≥99% 像素压在边框不透明处的最大矩形
   （视频只会从这个矩形里露出来，矩形边缘被边框盖住，底色和视频之间没有缝）。
2. 画布上「整张减去内框矩形」的区域铺一层实心底色（默认取边框飘带里最暗 10% 像素的中位色，
   可用 --color 指定），再把原边框 alpha 合成到上面。内框矩形内保持原样（原样透明/原样半透明）。
3. 输出 RGBA，尺寸不变。

用法：
  python x3_heroclub_frame_edge_fill.py <in.png> <out.png> [--color R,G,B] [--rect l,t,r,b]
验收：python x3_heroclub_frame_edge_check.py <out.png> 必须 PASS（四边第 0 行/列 100% 不透明）。

来由（2026-11-10）：艾琳娜 104703 / 星璃 104404 的边框上下左右外沿透明，俱乐部层视频与边框同尺寸叠放，
会从框外沿露出视频；现役其余 9 张都贴边。memory F:heroclub_interact_frame_format（必须贴满四边、后处理禁裁边）。
"""
import argparse

import numpy as np
from PIL import Image


def find_rect(a):
    """a: bool 不透明掩码。找四条边都 ≥99% 被盖住的最大内框矩形。"""
    h, w = a.shape
    best = None
    for l in range(10, w // 6):
        for r in range(w - 10, w - w // 6, -1):
            for t in range(40, h // 4, 3):
                if a[t, l:r + 1].mean() < 0.99:
                    continue
                for b in range(h - 40, h - h // 4, -3):
                    if a[b, l:r + 1].mean() < 0.99:
                        continue
                    if a[t:b + 1, l].mean() < 0.99 or a[t:b + 1, r].mean() < 0.99:
                        continue
                    area = (r - l) * (b - t)
                    if best is None or area > best[0]:
                        best = (area, l, t, r, b)
                    break
    if best is None:
        raise SystemExit("找不到四边都被边框盖住的内框矩形，需手动 --rect")
    return best[1:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--color", help="R,G,B 底色；默认取边框最暗像素中位色")
    ap.add_argument("--rect", help="l,t,r,b 内框矩形；默认自动")
    args = ap.parse_args()

    im = Image.open(args.src).convert("RGBA")
    arr = np.asarray(im)
    a = arr[:, :, 3] > 128
    l, t, r, b = map(int, args.rect.split(",")) if args.rect else find_rect(a)

    if args.color:
        col = tuple(int(x) for x in args.color.split(","))
    else:
        px = arr[a][:, :3].astype(np.float32)
        lum = px @ np.array([0.299, 0.587, 0.114])
        dark = px[lum <= np.percentile(lum, 10)]
        col = tuple(int(x) for x in np.median(dark, axis=0))

    base = Image.new("RGBA", im.size, col + (255,))
    hole = Image.new("L", im.size, 0)
    hole.paste(255, (l, t, r + 1, b + 1))
    base.putalpha(Image.eval(hole, lambda v: 255 - v))   # 内框矩形内底层透明
    base.alpha_composite(im)
    base.save(args.dst)
    print(f"rect=({l},{t},{r},{b}) color={col} -> {args.dst}")


if __name__ == "__main__":
    main()
