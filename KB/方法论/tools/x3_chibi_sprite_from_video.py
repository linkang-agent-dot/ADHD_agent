# -*- coding: utf-8 -*-
"""绿幕角色视频 → 透明序列帧图集(PNG) + 帧数据(JSON)，给 Q 版家园小人 / 2D 精灵用。

来历：2026-10-20 X3 Q版家园小样（KB\\产出-交互原型\\X3_Q版家园小样_20261020\\）。
抠色键复用 x3_emote_video_to_gif.py 的 soft_chroma_key（同目录 import）。

流程：
  1. ffmpeg 抽全部帧
  2. 选循环段：--mode loop  = 滑窗找「有动量且接缝最小」的窗口（idle/sit/sleep）
              --mode cycle = 自相关找步态周期，取一个整周期（walk 原地踏步）
              --window S E = 手动指定（含两端）
  3. 在窗口里均匀取 --frames 帧（cycle/loop 模式不取窗口末帧＝首帧，避免循环时重复一帧）
  4. 逐帧色键抠透明
  5. 锚点：--align none  所有帧用同一个锚（镜头锁死时最稳，保留自然起伏）
           --align x     每帧按「躯干带质心 x」水平对齐（去掉左右漂移，walk 用）
     锚点定义：foot＝脚底中心（地面线），hip＝臀部落点（--hip-frac 指定在人物 bbox 高度的比例）
  6. 统一缩放（--scale 或 --target-h＝人物高度像素），裁到全段并集框 + 留边，拼图集
  7. 输出：<prefix>.png 图集、<prefix>.json 帧数据、<prefix>_frames_check.png 逐帧目检图（棋盘底）、<prefix>_preview.gif 透明预览

用法：
  python x3_chibi_sprite_from_video.py --in walk.mp4 --prefix out/walk --frames 16 --mode cycle --align x --target-h 240
  python x3_chibi_sprite_from_video.py --in sit.mp4  --prefix out/sit  --frames 20 --mode loop --anchor hip --hip-frac 0.62 --scale 0.18
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from x3_emote_video_to_gif import soft_chroma_key, find_best_loop, build_gif  # noqa: E402


def extract(path, workdir):
    subprocess.run(["ffmpeg", "-v", "error", "-i", path, os.path.join(workdir, "f_%04d.png")], check=True)
    fs = sorted(os.path.join(workdir, f) for f in os.listdir(workdir) if f.startswith("f_"))
    fps = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=r_frame_rate", "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip()
    a, b = fps.split("/") if "/" in fps else (fps, "1")
    return fs, float(a) / float(b)


def small(p, n=96):
    return np.asarray(Image.open(p).convert("RGB").resize((n, n), Image.BILINEAR), dtype=np.float32)


def find_cycle(frames, lo=8, hi=60):
    """自相关找周期 L：平均 diff(i, i+L) 最小的 L；再挑接缝最小的起点。"""
    th = [small(p) for p in frames]
    n = len(th)
    best = None
    for L in range(lo, min(hi, n - 2)):
        d = np.mean([np.abs(th[i] - th[i + L]).mean() for i in range(0, n - L)])
        # 惩罚太短的周期（半步也会自相似），取局部最小里最小的
        if best is None or d < best[1] - 1e-9:
            best = (L, d)
    L = best[0]
    s_best = min(range(0, n - L), key=lambda s: np.abs(th[s] - th[s + L]).mean())
    seam = float(np.abs(th[s_best] - th[s_best + L]).mean())
    print(f"[cycle] 周期 L={L} 帧，起点 {s_best}，接缝 {seam:.2f}")
    return s_best, s_best + L, seam


def band_cx(a, bbox, f0=0.94, f1=1.0):
    """bbox 高度 [f0,f1] 区间那一条带的 alpha 质心 x。默认＝最底 6%（脚/裙摆），即「脚底中心」。
    ☠ 别用躯干带：侧面长发垂在背后，会把质心往后拖几十 px。"""
    x0, y0, x1, y1 = bbox
    h = y1 - y0
    band = a[y0 + int(h * f0): y0 + max(int(h * f1), int(h * f0) + 1), x0:x1]
    cols = band.sum(axis=0).astype(np.float64)
    if cols.sum() == 0:
        return (x0 + x1) / 2
    return x0 + float((cols * np.arange(len(cols))).sum() / cols.sum())


def checker(w, h, s=16):
    im = Image.new("RGB", (w, h), (200, 200, 200))
    d = ImageDraw.Draw(im)
    for y in range(0, h, s):
        for x in range(0, w, s):
            if (x // s + y // s) % 2:
                d.rectangle([x, y, x + s - 1, y + s - 1], fill=(235, 235, 235))
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--prefix", required=True)
    ap.add_argument("--frames", type=int, default=16)
    ap.add_argument("--mode", choices=["loop", "cycle", "all"], default="loop")
    ap.add_argument("--window", type=int, nargs=2)
    ap.add_argument("--min-win", type=float, default=2.0, help="loop 模式最短窗口秒数")
    ap.add_argument("--align", choices=["none", "x"], default="none")
    ap.add_argument("--anchor", choices=["foot", "hip"], default="foot")
    ap.add_argument("--hip-frac", type=float, default=0.6)
    ap.add_argument("--anchor-src", type=float, nargs=2, metavar=("X", "Y"),
                    help="手动锚点（源视频像素坐标，全段同一个点），坐姿臀部/睡姿用；会强制 --align none")
    ap.add_argument("--scale", type=float)
    ap.add_argument("--target-h", type=int)
    ap.add_argument("--pad", type=int, default=6)
    ap.add_argument("--hue", type=float, default=120)
    ap.add_argument("--tol", type=float, default=45)
    ap.add_argument("--sat", type=float, default=0.30)
    ap.add_argument("--soft", type=float, default=18)
    ap.add_argument("--cols", type=int, default=8)
    ap.add_argument("--crop-top", type=float, default=0.0, help="抠图前裁掉顶部比例（去画面外杂物）")
    a = ap.parse_args()

    tmp = tempfile.mkdtemp(prefix="chibi_sprite_")
    frames, fps = extract(a.inp, tmp)
    n = len(frames)
    print(f"[src] {n} 帧 @ {fps:.2f}fps")

    if a.window:
        s, e = a.window
        seam = float(np.abs(small(frames[s]) - small(frames[e])).mean())
    elif a.mode == "cycle":
        s, e, seam = find_cycle(frames)
    elif a.mode == "all":
        s, e = 0, n - 1
        seam = float(np.abs(small(frames[s]) - small(frames[e])).mean())
    else:
        want = int(round(a.min_win * fps))
        s, e, seam, _m = find_best_loop(frames, want)
    # 取帧：区间 [s, e) 均匀取（e 视为下一圈的首帧）
    idx = [int(round(s + (e - s) * k / a.frames)) for k in range(a.frames)]
    dur_s = (e - s) / fps
    play_fps = a.frames / dur_s if dur_s > 0 else 12
    print(f"[win] {s}..{e} ({dur_s:.2f}s) 接缝 {seam:.2f} → 取 {a.frames} 帧，播放 {play_fps:.1f}fps")

    keyed = []
    for i in idx:
        im = Image.open(frames[i]).convert("RGB")
        if a.crop_top > 0:
            im = im.crop((0, int(im.height * a.crop_top), im.width, im.height))
        k = soft_chroma_key(im, a.hue, a.tol, a.sat, a.soft)
        al = np.array(k.split()[3])
        # 去小碎块：只留最大连通区域附近（简单法：alpha<40 清零）
        al[al < 40] = 0
        k.putalpha(Image.fromarray(al))
        keyed.append(k)

    infos = []
    for k in keyed:
        al = np.array(k.split()[3])
        ys, xs = np.where(al > 128)
        bbox = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
        infos.append({"bbox": bbox, "cx": band_cx(al > 128, bbox)})

    # 锚点（源坐标）
    bottoms = np.array([b["bbox"][3] for b in infos])
    tops = np.array([b["bbox"][1] for b in infos])
    ground = float(np.median(bottoms))
    if a.anchor == "hip":
        ay = float(np.median(tops) + (ground - np.median(tops)) * a.hip_frac)
    else:
        ay = ground
    cxs = np.array([b["cx"] for b in infos])
    if a.anchor_src:
        a.align = "none"
        ay = a.anchor_src[1]
        cxs_med = a.anchor_src[0]
    else:
        cxs_med = float(np.median(cxs))
    if a.align == "x":
        ax_per = cxs
    else:
        ax_per = np.full(len(infos), cxs_med)
    drift_x = float(cxs.max() - cxs.min())
    drift_bottom = float(bottoms.max() - bottoms.min())
    print(f"[drift] 脚底带x漂移 {drift_x:.1f}px  脚底y漂移 {drift_bottom:.1f}px（源分辨率）")

    fig_h = float(np.median(bottoms - tops))
    if a.scale:
        sc = a.scale
    elif a.target_h:
        sc = a.target_h / fig_h
    else:
        sc = 240.0 / fig_h

    # 对齐后的并集框（相对锚点）
    L = min(b["bbox"][0] - ax for b, ax in zip(infos, ax_per))
    R = max(b["bbox"][2] - ax for b, ax in zip(infos, ax_per))
    T = min(b["bbox"][1] for b in infos) - ay
    B = max(b["bbox"][3] for b in infos) - ay
    p = a.pad / sc
    L, R, T, B = L - p, R + p, T - p, B + p
    cw, ch = int(np.ceil((R - L) * sc)), int(np.ceil((B - T) * sc))
    anc = (round(-L * sc, 1), round(-T * sc, 1))
    cells = []
    for k, ax in zip(keyed, ax_per):
        box = (ax + L, ay + T, ax + R, ay + B)
        c = k.crop(tuple(int(round(v)) for v in box)).resize((cw, ch), Image.LANCZOS)
        cells.append(c)

    cols = min(a.cols, len(cells))
    rows = (len(cells) + cols - 1) // cols
    atlas = Image.new("RGBA", (cols * cw, rows * ch), (0, 0, 0, 0))
    for i, c in enumerate(cells):
        atlas.paste(c, ((i % cols) * cw, (i // cols) * ch))
    os.makedirs(os.path.dirname(os.path.abspath(a.prefix)), exist_ok=True)
    atlas.save(a.prefix + ".png", optimize=True)
    # 单帧序列（Unity 直接导入用）：<prefix>_frames/<name>_00.png 起，尺寸一致、锚点一致
    name = os.path.basename(a.prefix)
    fdir = a.prefix + "_frames"
    os.makedirs(fdir, exist_ok=True)
    for i, c in enumerate(cells):
        c.save(os.path.join(fdir, f"{name}_{i:02d}.png"), optimize=True)

    meta = {
        "image": os.path.basename(a.prefix) + ".png", "frameFiles": f"{os.path.basename(a.prefix)}_frames/{os.path.basename(a.prefix)}_NN.png",
        "frameW": cw, "frameH": ch, "cols": cols, "count": len(cells),
        "fps": round(play_fps, 2), "anchor": {"x": anc[0], "y": anc[1], "type": a.anchor},
        "figureH": round(fig_h * sc, 1),
        "source": {"file": os.path.basename(a.inp), "frames": n, "fps": fps, "window": [s, e],
                   "picked": idx, "seam": round(seam, 2), "scale": round(sc, 4),
                   "driftX_px": round(drift_x * sc, 1), "driftFootY_px": round(drift_bottom * sc, 1),
                   "align": a.align},
    }
    with open(a.prefix + ".json", "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)

    # 目检图：棋盘底 + 锚点十字 + 帧号
    chk = checker(cols * cw, rows * ch)
    chk.paste(atlas, (0, 0), atlas)
    d = ImageDraw.Draw(chk)
    for i in range(len(cells)):
        ox, oy = (i % cols) * cw, (i // cols) * ch
        x, y = ox + anc[0], oy + anc[1]
        d.line([x - 6, y, x + 6, y], fill=(255, 0, 0), width=2)
        d.line([x, y - 6, x, y + 6], fill=(255, 0, 0), width=2)
        d.rectangle([ox, oy, ox + cw - 1, oy + ch - 1], outline=(120, 120, 120))
        d.text((ox + 3, oy + 2), str(i), fill=(0, 0, 0))
    chk.save(a.prefix + "_frames_check.png")
    # 透明 GIF 预览（帧与图集一致，方便直接看动作）
    build_gif(cells, a.prefix + "_preview.gif", int(round(1000 / play_fps)), 100)
    print(json.dumps(meta, ensure_ascii=False))


if __name__ == "__main__":
    main()
