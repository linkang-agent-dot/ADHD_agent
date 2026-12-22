# -*- coding: utf-8 -*-
r"""英雄皮肤展示 SBS（HeroSkin 第 20 列）出片验收一条龙：绿幕源片 → 碰边检测 + 抽帧平铺 → 本地色键 SBS → 透明效果预览。

为什么有它（2026-10-09 万圣四款实操）：每支展示视频出片后都要做同样四件事，手跑容易漏「碰边检测」——
转身/挥武器/法术特效一碰画面边缘，抠成 SBS 就是一刀直边（阿迪娜传奇 v1 28 帧、至尊变身 v1 141 帧中招）。

用法: python x3_showcase_sbs_qa.py <绿幕源片.mp4> <输出_sbs.mp4> [--tiles 14] [--half 608x1080]
产物（与 <输出_sbs.mp4> 同目录）:
  _帧检查_<名>.png         源片均匀抽帧平铺（看动作/道具/形象）
  <名>_透明效果预览.mp4     SBS 合成深灰底（看游戏里的观感）
  <输出_sbs.mp4>           1216x1080 30fps（每半 608x1080，左半预乘到黑）
判据: 碰边帧=四边 4px 内非绿像素占比 >0.2%；alpha 中间灰(20~235)/前景 均值 <3% 为佳（破布/羽毛多的会略高，看身体内部是否实心）。
依赖: 同目录 x3_heroclub_sbs_finalize.py（--half 参数）、工程 ffmpeg。
"""
import argparse, os, subprocess, sys
import cv2
import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
FF = r"C:\x3-project\client\Tools\VideoTools\ffmpeg\ffmpeg.exe"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("dst")
    ap.add_argument("--tiles", type=int, default=14)
    ap.add_argument("--half", default="608x1080")
    a = ap.parse_args()
    out_dir = os.path.dirname(os.path.abspath(a.dst)); name = os.path.splitext(os.path.basename(a.dst))[0]

    c = cv2.VideoCapture(a.src); tot = int(c.get(7)); fps = c.get(5) or 24
    want = set(int(i * (tot - 1) / (a.tiles - 1)) for i in range(a.tiles)); tiles = []; edge = []; n = 0
    while True:
        ok, f = c.read()
        if not ok:
            break
        b, g, r = [f[:, :, i].astype(int) for i in range(3)]
        fg = ~((g > r + 50) & (g > b + 50))
        if max(fg[:, :4].mean(), fg[:, -4:].mean(), fg[:4, :].mean(), fg[-4:, :].mean()) > 0.002:
            edge.append(n)
        if n in want:
            tiles.append(Image.fromarray(cv2.cvtColor(cv2.resize(f, (180, 320)), cv2.COLOR_BGR2RGB)))
        n += 1
    cols = 7; rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 180, rows * 320))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % cols) * 180, (i // cols) * 320))
    sheet.save(os.path.join(out_dir, f"_帧检查_{name}.png"))
    print(f"源片 {n} 帧 {n / fps:.1f}s | 碰边帧 {len(edge)}" + (f"（{edge[0]}..{edge[-1]}）" if edge else ""))

    subprocess.run([sys.executable, os.path.join(HERE, "x3_heroclub_sbs_finalize.py"), a.src, a.dst, "--half", a.half], check=True)

    c = cv2.VideoCapture(a.dst); vals = []; i = 0
    while True:
        ok, f = c.read()
        if not ok:
            break
        if i % 15 == 0:
            R = cv2.cvtColor(f[:, f.shape[1] // 2:], cv2.COLOR_BGR2GRAY).astype(int); fgv = R[R > 8]
            if len(fgv):
                vals.append(((fgv > 20) & (fgv < 235)).mean())
        i += 1
    print(f"alpha 中间灰均值 {100 * np.mean(vals):.2f}%  最大 {100 * max(vals):.2f}%")

    hw, hh = a.half.lower().split("x")
    prev = os.path.join(out_dir, f"{name}_透明效果预览.mp4")
    subprocess.run([FF, "-v", "error", "-y", "-i", a.dst, "-filter_complex",
                    f"[0:v]crop=iw/2:ih:0:0[c];[0:v]crop=iw/2:ih:iw/2:0,format=gray[al];color=c=0x2a2a36:s={hw}x{hh}:r=30[bg];"
                    "[c][al]alphamerge[fg];[bg][fg]overlay=shortest=1:format=auto,format=yuv420p",
                    "-c:v", "libx264", "-crf", "18", "-an", prev], check=True)
    print("预览:", prev)


if __name__ == "__main__":
    main()
