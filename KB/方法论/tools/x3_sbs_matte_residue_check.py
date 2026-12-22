# -*- coding: utf-8 -*-
"""X3 SBS 透明视频（左彩色 / 右 alpha，如 VideoRes/HeroSkin/*_entrance_sbs.mp4）抠像残留体检。

查「原图白底在封闭缝隙里没抠掉、alpha 不透明」→ 游戏里显示成白斑（11-13 黑五艾琳娜传说 skin02 线上 BUG）。
判据：彩色半边近白(min(RGB)>225) 且 alpha>200 的连通块，>150px 记大块；正常片应为 0 个大块
（盔甲/首饰高光只会是零星小点）。同时输出逐帧差分的静止帧/跳变帧统计供参考（不作为 BUG 判据）。

用法：python x3_sbs_matte_residue_check.py <mp4> [--every 30] [--mark out.png]
  mp4 可以直接给 LFS 对象路径（.git/lfs/objects/xx/yy/<oid>）。依赖 ffmpeg、Pillow、numpy、scipy。
"""
import argparse, glob, os, subprocess, sys, tempfile

import numpy as np
from PIL import Image
from scipy import ndimage


def blobs(path, min_px=150):
    im = np.asarray(Image.open(path).convert("RGB")).astype(int)
    half = im.shape[1] // 2
    c, a = im[:, :half], im[:, half:half * 2, 0]
    white = (c.min(axis=2) > 225) & (a > 200)
    lab, _ = ndimage.label(white)
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab)):
        s = int((lab[sl] == i + 1).sum())
        if s > min_px:
            out.append((s, sl[1].start, sl[0].start, sl[1].stop, sl[0].stop))
    return sorted(out, reverse=True), im, white


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mp4")
    ap.add_argument("--every", type=int, default=30, help="每 N 帧抽一帧")
    ap.add_argument("--mark", help="把首帧大白块标红合成到深色底，存这个 png")
    ns = ap.parse_args()
    tmp = tempfile.mkdtemp(prefix="sbs_chk_")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", ns.mp4, "-vf",
                    f"select='not(mod(n\\,{ns.every}))'", "-vsync", "0",
                    os.path.join(tmp, "f_%03d.png")], check=True)
    frames = sorted(glob.glob(os.path.join(tmp, "f_*.png")))
    hit = 0
    for p in frames:
        b, _, _ = blobs(p)
        hit += bool(b)
        print(os.path.basename(p), "大白块(px,x0,y0,x1,y1):", b)
    print(f"结论：{hit}/{len(frames)} 帧有不透明白底残留" + ("  ← 需重抠" if hit else "  OK"))
    if ns.mark and frames:
        _, im, white = blobs(frames[0])
        half = im.shape[1] // 2
        c = im[:, :half].copy(); a = im[:, half:half * 2, 0][..., None] / 255.0
        c[white] = [255, 0, 0]
        bg = np.zeros_like(c); bg[:] = [16, 24, 48]
        Image.fromarray((c * a + bg * (1 - a)).astype(np.uint8)).save(ns.mark)
        print("标注图:", ns.mark)
    return 1 if hit else 0


if __name__ == "__main__":
    sys.exit(main())
