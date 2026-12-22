# -*- coding: utf-8 -*-
"""SBS 透明视频（左彩右 alpha）全片全身「白边热点」扫描。

为什么：用户只说「还有白边」不给位置时，盯局部框必漏；按帧抽样 + 外轮廓带检测把热点全列出来。
判据：外轮廓带（离 alpha<0.1 的透明区 ≤ --band px）内、alpha>0.15、低饱和(max-min<30)、高亮(min>150)、非暖色(r-b<22)
     = 白底残留热点。暖色排除是为了不把皮肤/金饰高光算进去。
输出：
  <out>_sheet.png   每 --step 帧一格，深色底合成 + 红色标热点
  <out>_hotspots.csv 帧, 区域(按人物高度分 头/肩颈/躯干手臂/腿/裙摆 × 左右), 热点像素数
用法：python x3_sbs_white_edge_scan.py <sbs.mp4> <out前缀> [--step 10] [--band 6] [--bg 40,30,25]
来源：2026-11-11 星璃 104405 预览 SBS 第 3 轮（leader：全片全身扫）。
"""
import argparse, subprocess, csv
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage


def hot(fr, band):
    W = fr.shape[1] // 2
    c = fr[:, :W].astype(np.int32)
    a = fr[:, W:, 0].astype(np.float32) / 255
    r, b = c[..., 0], c[..., 2]
    mn, mx = c.min(-1), c.max(-1)
    near = ndimage.binary_dilation(a < 0.1, iterations=band)
    return near & (a > 0.15) & ((mx - mn) < 30) & (mn > 150) & ((r - b) < 22), a, c


def region(y, x, H, cx):
    yy = y / H
    part = "头" if yy < 0.17 else "肩颈" if yy < 0.27 else "躯干手臂" if yy < 0.5 else "腿" if yy < 0.82 else "裙摆靴"
    return part + ("左" if x < cx else "右")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--step", type=int, default=10)
    ap.add_argument("--band", type=int, default=6)
    ap.add_argument("--bg", default="40,30,25")
    A = ap.parse_args()
    bg = np.array(list(map(int, A.bg.split(","))), np.float32)
    w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height",
                                    "-of", "csv=p=0", A.inp], capture_output=True, text=True).stdout.strip().split(","))
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", A.inp, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    tiles, rows, i = [], [], 0
    while True:
        buf = p.stdout.read(w * h * 3)
        if len(buf) < w * h * 3:
            break
        if i % A.step == 0:
            fr = np.frombuffer(buf, np.uint8).reshape(h, w, 3)
            m, a, c = hot(fr, A.band)
            comp = (c * a[..., None] + bg * (1 - a[..., None])).clip(0, 255).astype(np.uint8)
            ys, xs = np.where(a > 0.5)
            cx = xs.mean() if len(xs) else w / 4
            vis = comp.copy()
            vis[ndimage.binary_dilation(m, iterations=1)] = [255, 0, 0]
            im = Image.fromarray(vis).resize((w // 4, h // 2))
            ImageDraw.Draw(im).text((4, 4), f"#{i} {int(m.sum())}", fill=(255, 255, 0))
            tiles.append(im)
            lab, n = ndimage.label(ndimage.binary_dilation(m, iterations=2))
            for k in range(1, n + 1):
                yy, xx = np.where((lab == k) & m)
                if len(yy) >= 6:
                    rows.append([i, region(yy.mean(), xx.mean(), h, cx), int(xx.mean()), int(yy.mean()), len(yy)])
        i += 1
    cols = 9
    tw, th = tiles[0].size
    sheet = Image.new("RGB", (cols * tw, ((len(tiles) + cols - 1) // cols) * th), "black")
    for j, t in enumerate(tiles):
        sheet.paste(t, ((j % cols) * tw, (j // cols) * th))
    sheet.save(A.out + "_sheet.png")
    with open(A.out + "_hotspots.csv", "w", newline="", encoding="utf-8-sig") as f:
        wr = csv.writer(f); wr.writerow(["帧", "区域", "x", "y", "像素数"]); wr.writerows(rows)
    tot = {}
    for r_ in rows:
        tot.setdefault(r_[1], [0, set()]); tot[r_[1]][0] += r_[4]; tot[r_[1]][1].add(r_[0])
    for k, (px, fs) in sorted(tot.items(), key=lambda kv: -kv[1][0]):
        print(f"{k}\t像素合计 {px}\t出现帧 {min(fs)}-{max(fs)}（{len(fs)} 帧）")


if __name__ == "__main__":
    main()
