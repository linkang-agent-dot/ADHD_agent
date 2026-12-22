# -*- coding: utf-8 -*-
"""烘焙图集按亮度分位提亮（与 AIDocs/BlackFriday-MarchSkin/unity_hero/brighten_atlas.py 同一算法，参数化）。

用法: python brighten_atlas.py <源图集 png> <输出 png> [--target 0.17,0.25,0.36,0.52,0.70,0.94] [--compare <对比 jpg>]
      python brighten_atlas.py --measure <贴图> [<贴图> ...]   # 只量亮度分位不输出（量同类现网参照的贴图，给 --target 取值）
  --target：输出图在亮度分位 p10 / p25 / p50 / p75 / p90 / p99 处要达到的值（sRGB 亮度，排除 < 0.02 的近黑 / 空白纹素）。
           缺省 = 铜羽战扇定稿目标（2026-11-16 用户「对比其他船只，我们的船有点偏黑」→ 提亮后确认「可以，就这样」）。
           想保留暗色主题（午夜黑豹）时只抬亮部：0.06,0.10,0.17,0.32,0.62,0.92。
  缺省只抬不压：每档实际目标 = max(源图分位, --target)。亮色船（白天鹅中位 0.522）某些档本来就超过铜羽目标，
           死套会把这几档压暗、整船发灰（2026-12-04 发条舰 / 天鹅）。确实要压暗时加 --allow-darken。
为什么要提亮：工程里现网节庆船皮是自带高光的手绘图（图集中位约 0.35~0.38），Blender / 混元烘出来的偏固有色，中位常只有 0.2 出头，
  同一套大地图光照下船身中间调只有现网船的一半。
做法：源图分位 → 目标分位做单调曲线（sRGB、PCHIP，过 (0,0) 与 (1,1)：黑仍黑、白不爆），每个像素 rgb 按亮度比例缩放（色相不变，单通道超 1 截断）。
源图不动；输出另存。打印前后分位。带 alpha 的图集只改 RGB、alpha 原样写回（材质开 _CUTOFF_ON 的镂空靠它），全透明纹素不计入分位。
"""
import argparse

import numpy as np
from PIL import Image
from scipy.interpolate import PchipInterpolator

Q = (10, 25, 50, 75, 90, 99)
COPPER = (0.17, 0.25, 0.36, 0.52, 0.70, 0.94)
W = np.array([0.299, 0.587, 0.114])


def strict_quantiles(qs, eps=1e-4):
    """PCHIP 要求节点 x 严格递增，曲线两端另接 (0,0) / (1,1)，所以分位还得落在 (0, 1) 内。
    大片同色纹素、调色板 PNG（现有船图集就是）会让分位重复，纯白纹素占 1% 以上会让 p99 = 1.0，
    原样建曲线直接 ValueError。这里只挪 1e-4 量级把它们拉开，不影响曲线形状。"""
    qs = np.clip(np.asarray(qs, np.float64), eps, 1.0 - eps * (len(qs) + 1))
    for k in range(1, len(qs)):
        qs[k] = max(qs[k], qs[k - 1] + eps)
    return qs


def lum_used(path):
    """返回 (sRGB 亮度, 参与分位的掩码, RGBA8)：排除 < 0.02 的近黑 / 空白纹素与全透明纹素。"""
    rgba8 = np.asarray(Image.open(path).convert("RGBA"))
    lum = (rgba8[..., :3].astype(np.float64) / 255) @ W
    return lum, (lum > 0.02) & (rgba8[..., 3] > 0), rgba8


def measure(paths):
    for p in paths:
        lum, used, _ = lum_used(p)
        q = np.percentile(lum[used], Q) if used.any() else [float("nan")] * len(Q)
        print("%s  p10/25/50/75/90/99 = %s" % (p, ",".join("%.3f" % v for v in q)))


def main():
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "--measure":
        return measure(sys.argv[2:])
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--target", default=",".join(str(v) for v in COPPER))
    ap.add_argument("--compare")
    ap.add_argument("--allow-darken", action="store_true", help="按 --target 原值，允许把源图某档压暗")
    a = ap.parse_args()
    tgt = [float(v) for v in a.target.split(",")]
    assert len(tgt) == len(Q) and all(x < y for x, y in zip(tgt, tgt[1:])), "target 要 6 个、单调递增"
    src_img = Image.open(a.src)
    has_alpha = src_img.mode in ("RGBA", "LA", "PA") or "transparency" in src_img.info
    lum, used, rgba8 = lum_used(a.src)                # 全透明纹素（镂空处的底色）不参与分位
    rgb = rgba8[..., :3].astype(np.float64) / 255
    if not used.any():
        raise SystemExit(f"{a.src} 没有亮度 > 0.02 的纹素（全黑 / 空图），无法按分位提亮")
    qs = strict_quantiles(np.percentile(lum[used], Q))
    if not a.allow_darken:
        tgt = np.maximum(tgt, qs).tolist()   # 两条都严格递增 → 逐档取大仍严格递增
    print("target used", np.round(tgt, 3).tolist(), "(allow-darken)" if a.allow_darken else "(只抬不压)")
    curve = PchipInterpolator(np.concatenate([[0.0], qs, [1.0]]), np.concatenate([[0.0], tgt, [1.0]]))
    ratio = np.where(lum > 1e-4, curve(lum) / np.maximum(lum, 1e-4), 1.0)
    out = np.clip(rgb * ratio[..., None], 0, 1)
    img = Image.fromarray((out * 255 + 0.5).astype(np.uint8), "RGB")
    if has_alpha:
        img.putalpha(Image.fromarray(rgba8[..., 3]))  # 只改 RGB，alpha 原样写回
    img.save(a.dst)
    nq = np.percentile((out @ W)[used], Q)
    print("src q", np.round(qs, 3).tolist(), "-> new q", np.round(nq, 3).tolist(), "->", a.dst)
    if a.compare:
        s = Image.new("RGB", (1536, 768))
        s.paste(Image.open(a.src).convert("RGB").resize((768, 768)), (0, 0))
        s.paste(img.convert("RGB").resize((768, 768)), (768, 0))
        s.save(a.compare, quality=85)


if __name__ == "__main__":
    main()
