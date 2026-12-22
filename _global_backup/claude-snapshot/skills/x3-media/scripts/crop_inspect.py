#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys as _sys


def _say(msg):
    """安全打印：Windows 控制台默认 GBK，路径里带中文/特殊字符时 print 会抛
    UnicodeEncodeError 让整个脚本挂掉（2026-09-16 中文 KB 路径实撞，被迫改用内联 PIL 代替本工具）。
    走 stdout.buffer 直写 UTF-8 字节，不依赖控制台编码，也不用 reconfigure。"""
    data = (str(msg) + chr(10)).encode("utf-8", "replace")
    try:
        _sys.stdout.buffer.write(data)
        _sys.stdout.buffer.flush()
    except Exception:
        _sys.stdout.write(str(msg).encode("ascii", "replace").decode("ascii") + chr(10))


"""crop_inspect.py — 把大图的局部裁出来放大，供 Read 工具目检。

验收 AI 出图时最高频的动作：手/脸/道具在整图里只占几十像素，直接 Read 整图看不出崩没崩。
本脚本把指定区域裁出并放大到便于目检的尺寸，落到 scratchpad（默认）或指定目录。

用法：
  # 按绝对像素框裁（left top right bottom，原图坐标系）
  python crop_inspect.py <图片> --box 790 520 1090 820 --name hand_orb

  # 按相对比例裁（0~1），不用先查图片尺寸
  python crop_inspect.py <图片> --rel 0.68 0.25 0.95 0.40 --name hand_orb

  # 常用预设：把整图切成 3x3 九宫格全部导出，快速定位问题区域
  python crop_inspect.py <图片> --grid3

输出路径默认 %TEMP%\claude_crop_inspect\，用 --out 改。
"""
import argparse, os, sys, tempfile
from PIL import Image

def save(im, box, out_dir, name, target):
    c = im.crop(box)
    w, h = c.size
    if max(w, h) < target:
        s = target / max(w, h)
        c = c.resize((int(w * s), int(h * s)), Image.LANCZOS)
    p = os.path.join(out_dir, f"{name}.png")
    c.save(p)
    _say(f"{p}  <- box={box} size={c.size}")
    return p

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--box", nargs=4, type=int, metavar=("L", "T", "R", "B"))
    ap.add_argument("--rel", nargs=4, type=float, metavar=("L", "T", "R", "B"))
    ap.add_argument("--grid3", action="store_true", help="切 3x3 九宫格全导出")
    ap.add_argument("--name", default="crop")
    ap.add_argument("--out", default=os.path.join(tempfile.gettempdir(), "claude_crop_inspect"))
    ap.add_argument("--target", type=int, default=600, help="放大后长边像素，默认600")
    a = ap.parse_args()

    im = Image.open(a.image)
    W, H = im.size
    os.makedirs(a.out, exist_ok=True)
    _say(f"源图 {W}x{H}  ->  {a.out}")

    if a.grid3:
        for r in range(3):
            for col in range(3):
                box = (col * W // 3, r * H // 3, (col + 1) * W // 3, (r + 1) * H // 3)
                save(im, box, a.out, f"{a.name}_r{r}c{col}", a.target)
    elif a.rel:
        l, t, r, b = a.rel
        save(im, (int(l * W), int(t * H), int(r * W), int(b * H)), a.out, a.name, a.target)
    elif a.box:
        save(im, tuple(a.box), a.out, a.name, a.target)
    else:
        ap.error("需要 --box / --rel / --grid3 之一")

if __name__ == "__main__":
    sys.exit(main())
