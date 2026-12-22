# -*- coding: utf-8 -*-
"""圆形头像「超框」检查 + 修复工具（X3 英雄头像 / 任何走圆框的方形图标通用）

背景：X3 英雄头像 256×256 显示在**圆形头像框**里，而 prefab（如 Res/UI/Prefab/Map/HeroHeadTemplate）
      **没有 Mask / RectMask2D** —— PNG 的 alpha 就是最终形状，超出内切圆的部分会直接压在圆框外面露出来。
      所以「有没有超框」只能靠图本身的 alpha 判定。

判据：可见像素（alpha > THR）必须落在内切圆内。
      max_r = 最远可见像素距离 / 半径。**max_r≈1.414(√2) = 整张方图满幅，根本没做圆形收边**。
      现网合规基准：下半部圆外占比 = 0.00%（下缘顺弧收），上半部允许小幅出头（老资源实测 ≤2.7%）。

用法：
  python avatar_circle_fit.py check  <目录>                    # 全量体检，按超框程度排序
  python avatar_circle_fit.py sheet  <目录> [文件...]           # 出目检图（灰格底+红色内切圆）
  python avatar_circle_fit.py apply  <目录> <文件...>           # alpha ∩ 内切圆，原地覆盖（先自动备份）
      --inset 1.0     半径内缩 px
      --feather 1.5   羽化宽度 px
      --ss 4          超采样倍率
      --upper-relax 0 上半部半径放宽系数（0=严格正圆；0.02=上半允许出头 2%，贴合老资源惯例，
                      可保住兔耳/帽檐/马尾这类靠出头撑轮廓的剪影）
      --backup <dir>  备份目录（默认 <目录>/_backup_circlefit）

注意：只改 alpha，RGB 不动，.meta 不动。前提是 meta 里 alphaUsage:1 + alphaIsTransparency:1
      （X3 头像默认满足；若某图 meta 是 alphaSource=None，新 alpha 运行时不生效，需先改导入设置）。

🪤 两个必踩的坑：
  1. X3 客户端这些 PNG 走 **Git LFS**：`git show <ref>:<path>` 只拿到 130B 指针（不报错、PIL 打不开），
     要真图必须 `git show <ref>:<path> | git lfs smudge > out.png`。对比「上游新版 vs 本地版」时用得上。
  2. **动图前先 `git fetch` + `git log -1 origin/dev -- <文件>` 看上游有没有重做**，
     否则可能在旧版上裁完、提交时把美术的新图盖掉（2026-08-07 实踩）。
"""
import os
import sys
import glob
import shutil
import argparse

import numpy as np
from PIL import Image, ImageDraw

THR = 8  # alpha 阈值：>8 视为可见像素（滤掉柔边尾巴的极低 alpha）


# ---------- 度量 ----------
def measure(alpha, w, h, thr=THR):
    """返回 (全图圆外%, 下半部圆外%, max_r)。圆 = 内切圆，半径 min(w,h)/2。"""
    cx, cy = (w - 1) / 2.0, (h - 1) / 2.0
    r = min(w, h) / 2.0
    yy, xx = np.mgrid[0:h, 0:w]
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    vis = alpha > thr
    if not vis.any():
        return 0.0, 0.0, 0.0
    lower = yy >= cy
    vis_l = vis & lower
    out = vis & (dist > r)
    return (100.0 * int(out.sum()) / int(vis.sum()),
            100.0 * int((out & lower).sum()) / int(vis_l.sum()) if vis_l.any() else 0.0,
            float(dist[vis].max() / r))


def cmd_check(args):
    rows = []
    for p in sorted(glob.glob(os.path.join(args.dir, "*.png"))):
        im = Image.open(p).convert("RGBA")
        w, h = im.size
        a = np.array(im)[:, :, 3]
        o, ol, mr = measure(a, w, h)
        rows.append((os.path.basename(p), f"{w}x{h}", o, ol, mr))
    rows.sort(key=lambda t: -t[3])
    print(f"共 {len(rows)} 张（alpha>{THR}）")
    print(f"{'文件':<34}{'尺寸':>10}{'圆外%':>9}{'下半圆外%':>11}{'maxR':>8}")
    for n, s, o, ol, mr in rows:
        print(f"{n:<34}{s:>10}{o:>9.2f}{ol:>11.2f}{mr:>8.3f}")
    bad = [r for r in rows if r[3] >= 0.005]
    clean = len(rows) - len(bad)
    print(f"\n下半部圆外=0.00%: {clean}/{len(rows)}；下半部超框 {len(bad)} 张：")
    for n, _, o, ol, mr in bad:
        flag = "  ← 方图满幅未收边" if mr > 1.35 else ""
        print(f"   {n:<32} 下半 {ol:6.2f}%  全图 {o:6.2f}%  maxR {mr:.3f}{flag}")
    return rows


# ---------- 修复 ----------
def circle_mask(w, h, inset, feather, ss, upper_relax=0.0):
    """ss× 超采样的软圆遮罩，[0,1] float32，shape=(h,w)。
    upper_relax>0 时上半部半径放宽（下半部始终严格），用于保住向上出头的剪影。"""
    cx, cy = (w - 1) / 2.0, (h - 1) / 2.0
    r_base = min(w, h) / 2.0 - inset
    off = (np.arange(ss) + 0.5) / ss - 0.5
    ys = (np.arange(h)[:, None] + off[None, :]).reshape(-1)
    xs = (np.arange(w)[:, None] + off[None, :]).reshape(-1)
    dy = (ys - cy)[:, None]
    dx = (xs - cx)[None, :]
    dist = np.sqrt(dy ** 2 + dx ** 2)
    if upper_relax > 0:
        r = np.where(dy < 0, r_base * (1.0 + upper_relax), r_base)
    else:
        r = r_base
    m = np.clip((r - dist) / feather + 0.5, 0.0, 1.0).astype(np.float32)
    return m.reshape(h, ss, w, ss).mean(axis=(1, 3))


def cmd_apply(args):
    bak = args.backup or os.path.join(args.dir, "_backup_circlefit")
    os.makedirs(bak, exist_ok=True)
    print(f"{'文件':<26}{'圆外% 前→后':>22}{'下半% 前→后':>22}{'maxR 前→后':>20}")
    for name in args.files:
        p = os.path.join(args.dir, name)
        if not os.path.exists(p):
            print(f"!! 缺失 {name}")
            continue
        shutil.copy2(p, os.path.join(bak, name))
        arr = np.array(Image.open(p).convert("RGBA"))
        h, w = arr.shape[:2]
        a0 = arr[:, :, 3].copy()
        m = circle_mask(w, h, args.inset, args.feather, args.ss, args.upper_relax)
        arr[:, :, 3] = np.clip(np.rint(a0.astype(np.float32) * m), 0, 255).astype(np.uint8)
        Image.fromarray(arr, "RGBA").save(p, "PNG")
        b, c = measure(a0, w, h), measure(arr[:, :, 3], w, h)
        print(f"{name:<26}{b[0]:>10.2f} → {c[0]:<8.2f}{b[1]:>10.2f} → {c[1]:<8.2f}{b[2]:>9.3f} → {c[2]:<8.3f}")
    print(f"\n备份: {bak}   （git 仓内也可直接 git restore 回滚）")


# ---------- 目检图 ----------
def _checker(size, s=10):
    im = Image.new("RGB", (size, size), (92, 92, 98))
    dd = ImageDraw.Draw(im)
    for y in range(0, size, s):
        for x in range(0, size, s):
            if (x // s + y // s) % 2 == 0:
                dd.rectangle([x, y, x + s - 1, y + s - 1], fill=(124, 124, 132))
    return im


def cmd_sheet(args):
    files = args.files or [os.path.basename(p) for p in sorted(glob.glob(os.path.join(args.dir, "*.png")))][:16]
    cell, cols = 180, 4
    rows_n = (len(files) + cols - 1) // cols
    sheet = Image.new("RGB", (cell * cols, (cell + 18) * rows_n), (36, 36, 42))
    d0 = ImageDraw.Draw(sheet)
    for i, name in enumerate(files):
        p = os.path.join(args.dir, name)
        if not os.path.exists(p):
            continue
        im = Image.open(p).convert("RGBA").resize((cell, cell), Image.LANCZOS)
        bg = _checker(cell)
        bg.paste(im, (0, 0), im)
        ImageDraw.Draw(bg).ellipse([1, 1, cell - 2, cell - 2], outline=(255, 40, 40), width=3)
        cx, cy = i % cols, i // cols
        sheet.paste(bg, (cx * cell, cy * (cell + 18)))
        d0.text((cx * cell + 4, cy * (cell + 18) + cell + 3), name, fill=(232, 232, 232))
    out = args.out or os.path.join(os.getcwd(), "avatar_circle_sheet.png")
    sheet.save(out)
    print(out, sheet.size)


def main():
    ap = argparse.ArgumentParser(description="圆形头像超框检查/修复", formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("check", help="全量体检")
    c.add_argument("dir")
    c.set_defaults(func=cmd_check)

    a = sub.add_parser("apply", help="alpha ∩ 内切圆，原地覆盖")
    a.add_argument("dir")
    a.add_argument("files", nargs="+")
    a.add_argument("--inset", type=float, default=1.0)
    a.add_argument("--feather", type=float, default=1.5)
    a.add_argument("--ss", type=int, default=4)
    a.add_argument("--upper-relax", dest="upper_relax", type=float, default=0.0)
    a.add_argument("--backup", default=None)
    a.set_defaults(func=cmd_apply)

    s = sub.add_parser("sheet", help="出目检图")
    s.add_argument("dir")
    s.add_argument("files", nargs="*")
    s.add_argument("--out", default=None)
    s.set_defaults(func=cmd_sheet)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    sys.exit(main())
