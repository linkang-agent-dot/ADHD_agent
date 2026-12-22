#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
x3_emote_video_to_gif.py — X3 聊天表情(Emoticons)动图统一管线：绿幕视频 → 透明循环 GIF + 静态 icon

固化 2026-07-27 用户裁决的「正路」（见 KB video-model-routing §3.5）：
    绿幕首帧 → seedance/kling 出视频 → 本脚本切帧 + 色键 + 合成 GIF
禁止的歪路（静态图假动效 / AI 4x4 sprite sheet）不在本脚本内提供。

本脚本做四件事：
  1) 滑窗找**最优循环段**（首尾帧差最小），而不是傻剪前 N 秒
  2) 逐帧**软色键**抠绿（保留半透明边缘 + 溢绿压制），不用 remove_background
  3) 合成 GIF：全局调色板 + **LSD background == GCE transparency**（UniGifDecoder 铁律，
     不满足会在游戏里显灰底/白框，见 reference_x3_cosmetic_resource_paths）
  4) 顺带导出 256×256 静态 icon（表情面板缩略图）

用法：
  python x3_emote_video_to_gif.py --in green.mp4 --outdir OUT --name AnnivStarlight01
  # 常用可调：--frames 16 --size 160 --icon-size 256 --alpha-th 128 --tol 45 --sat 0.30

产物（--name N）：
  OUT/N.gif                透明循环 GIF（落库到 client Res/UI/Gif/N.bytes）
  OUT/N.bytes              同 gif 的副本，直接可落库
  OUT/icon_global_N.png    256 静态 icon（落库到 Res/UI/Spirits/Emoticons/Icon/）
  OUT/_frames_N/           抠完的逐帧 PNG（复查用）

验收（脚本自己打印，全绿才算过）：
  bg==trans / 帧数 / 尺寸 / 文件大小(现役带宽 100-270KB) / 首尾循环差 / 帧间平均差(动没动)
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

import numpy as np
from PIL import Image

TRANS_INDEX = 255  # 预留给透明的调色板槽位；同时写进 LSD background


# --------------------------------------------------------------------------- #
# ffmpeg / ffprobe
# --------------------------------------------------------------------------- #
def probe(path: str) -> dict:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height,r_frame_rate,nb_frames,duration",
         "-of", "json", path],
        capture_output=True, text=True, check=True,
    ).stdout
    st = json.loads(out)["streams"][0]
    num, den = st["r_frame_rate"].split("/")
    st["fps"] = float(num) / float(den or 1)
    return st


def extract_all_frames(path: str, workdir: str) -> list[str]:
    subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-vsync", "0",
         os.path.join(workdir, "f_%05d.png")],
        check=True,
    )
    return sorted(
        os.path.join(workdir, f) for f in os.listdir(workdir) if f.startswith("f_")
    )


# --------------------------------------------------------------------------- #
# 色键
# --------------------------------------------------------------------------- #
def soft_chroma_key(im: Image.Image, hue=120.0, tol=45.0, sat=0.30,
                    soft=18.0) -> Image.Image:
    """软色键：色相环距离在 [tol-soft, tol] 之间做线性羽化，保住抗锯齿边和星芒。"""
    rgb = np.array(im.convert("RGB"), dtype=np.float32)
    R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    hsv = np.array(im.convert("HSV"), dtype=np.float32)
    Hh = hsv[..., 0] / 255.0 * 360.0
    Ss = hsv[..., 1] / 255.0

    dh = np.abs(((Hh - hue + 180.0) % 360.0) - 180.0)
    inner = max(tol - soft, 1.0)
    # dh<=inner 全透明；dh>=tol 全不透明；中间线性
    a = np.clip((dh - inner) / max(tol - inner, 1e-6), 0.0, 1.0)
    a = np.where(Ss <= sat, 1.0, a)  # 低饱和(白/灰/金高光)一律保留
    alpha = (a * 255.0).astype(np.uint8)

    # 溢色压制：跟幕布色走（2026-10-19 黑五艾琳娜绿衣实证：原来写死压绿，
    # 品红幕 --hue 300 时照样把 G 压到 max(R,B)，森林绿上衣被压成黑）
    hue_n = hue % 360.0
    if 60.0 <= hue_n <= 180.0:          # 绿幕：G 高于 max(R,B) 的地方把 G 压下来
        spill = G > np.maximum(R, B)
        G2 = np.where(spill, np.maximum(R, B), G)
        R1, B1 = R, B
    elif 270.0 <= hue_n <= 330.0:       # 品红幕
        # R、B 都高于 G 的部分 = 品红溢色，按 min(R,B)-G 的量同时压 R、B（G 不动，绿衣保住）
        m = np.clip(np.minimum(R, B) - G, 0.0, None)
        R1, B1, G2 = R - m, B - m, G
    else:                               # 其它幕布色：不做溢色压制
        R1, B1, G2 = R, B, G
    hard = alpha == 0
    R2 = np.where(hard, 0, R1)
    B2 = np.where(hard, 0, B1)
    G2 = np.where(hard, 0, G2)
    return Image.fromarray(np.dstack([R2, G2, B2, alpha]).astype(np.uint8), "RGBA")


# --------------------------------------------------------------------------- #
# 循环段
# --------------------------------------------------------------------------- #
def _small(im: Image.Image, n=64) -> np.ndarray:
    return np.asarray(im.convert("RGB").resize((n, n), Image.BILINEAR), dtype=np.float32)


def find_best_loop(frames: list[str], want: int,
                   motion_floor_ratio: float = 0.6) -> tuple[int, int, float, float]:
    """在全片里滑窗找循环段：**先卡住"真的在动"，再在合格窗口里挑接缝最小的**。

    ☠ 2026-09-07 教训：只按 seam 最小挑，会选中片子里"什么都没动"的那一段
    （静止段 seam≈0 必然夺冠）——接缝完美但等于废片。所以必须先设动量门槛。

    返回 (start, end, seam, motion)。motion = 窗口内相邻帧平均像素差。
    """
    thumbs = [_small(Image.open(p)) for p in frames]
    n = len(thumbs)
    step = [float(np.abs(thumbs[i] - thumbs[i + 1]).mean()) for i in range(n - 1)]
    whole = float(np.mean(step)) if step else 0.0
    floor = whole * motion_floor_ratio
    print(f"[loop] 全片帧间平均差={whole:.2f} → 窗口动量门槛={floor:.2f}")

    if n <= want:
        return 0, n - 1, float(np.abs(thumbs[0] - thumbs[-1]).mean()), whole

    def motion(s, e):
        return float(np.mean(step[s:e])) if e > s else 0.0

    best = None
    fallback = None
    for win in range(want, n + 1):
        for s in range(0, n - win + 1):
            e = s + win - 1
            seam = float(np.abs(thumbs[s] - thumbs[e]).mean())
            m = motion(s, e)
            if fallback is None or seam < fallback[2] - 1e-9:
                fallback = (s, e, seam, m)
            if m < floor:
                continue                      # 静止段直接淘汰
            if best is None or seam < best[2] - 1e-9:
                best = (s, e, seam, m)
    if best is None:
        print("[loop] ⚠ 没有窗口过动量门槛 —— 源片可能整体太静，回退到最小接缝窗口")
        return fallback
    return best


# --------------------------------------------------------------------------- #
# GIF
# --------------------------------------------------------------------------- #
def build_gif(rgba_frames: list[Image.Image], out_path: str, duration_ms: int,
              alpha_th: int) -> None:
    """全局调色板 + TRANS_INDEX 预留 + background==transparency。"""
    # 1) 用所有帧的不透明像素采样出 255 色全局调色板
    sample = Image.new("RGB", (len(rgba_frames) * rgba_frames[0].width,
                               rgba_frames[0].height), (255, 255, 255))
    for i, fr in enumerate(rgba_frames):
        flat = Image.new("RGB", fr.size, (255, 255, 255))
        flat.paste(fr, (0, 0), fr)
        sample.paste(flat, (i * fr.width, 0))
    pal_img = sample.convert("P", palette=Image.ADAPTIVE, colors=TRANS_INDEX)
    pal = pal_img.getpalette()[: TRANS_INDEX * 3]
    pal += [255, 255, 255]  # 透明槽设白：对齐现役表情，避免双线性过滤黑边渗色
    pal_ref = Image.new("P", (1, 1))
    pal_ref.putpalette(pal)

    out_frames = []
    for fr in rgba_frames:
        flat = Image.new("RGB", fr.size, (255, 255, 255))
        flat.paste(fr, (0, 0), fr)
        q = flat.quantize(palette=pal_ref, dither=Image.Dither.NONE)
        arr = np.array(q)
        arr[np.array(fr.getchannel("A")) < alpha_th] = TRANS_INDEX
        q2 = Image.fromarray(arr, "P")
        q2.putpalette(pal)
        out_frames.append(q2)

    out_frames[0].save(
        out_path, format="GIF", save_all=True, append_images=out_frames[1:],
        duration=duration_ms, loop=0, disposal=2,
        transparency=TRANS_INDEX, background=TRANS_INDEX, optimize=False,
    )


def verify_gif(path: str) -> dict:
    with open(path, "rb") as f:
        head = f.read(13)
    packed = head[10]
    bg_index = head[11]
    im = Image.open(path)
    trans = im.info.get("transparency")
    n = getattr(im, "n_frames", 1)
    return {
        "size": im.size,
        "frames": n,
        "bg_index": bg_index,
        "trans_index": trans,
        "bg_eq_trans": bg_index == trans,
        "has_gct": bool(packed & 0x80),
        "bytes": os.path.getsize(path),
    }


# --------------------------------------------------------------------------- #
def preview_sheet(paths: list[str], out_path: str, sizes=(256, 160, 96),
                  hue=120.0, tol=45.0, sat=0.30, soft=18.0) -> None:
    """选版用：把若干绿幕候选静帧抠透明，按**实际落库尺寸**并排贴深色底出一张对照图。

    为什么要这步：AI 出图默认 1024²+，但表情 GIF 实际只有 160×160。在 1024 上分不出高下的
    两版，缩到 160/96 差距立刻出来（细碎装饰变噪点、渐变光晕糊成色块）。**判读性在落库尺寸上判**。
    """
    from PIL import ImageDraw

    BG = (40, 40, 50)
    cell_w = 60 + sizes[0] + 40 + max(sizes[1:]) + 40
    cell_h = 70 + max(sizes[0], sizes[1] + 40 + sizes[2]) + 40
    sheet = Image.new("RGB", (cell_w * len(paths), cell_h), BG)
    d = ImageDraw.Draw(sheet)

    for i, p in enumerate(paths):
        k = soft_chroma_key(Image.open(p), hue, tol, sat, soft)
        arr = np.asarray(k.getchannel("A"))
        trans = float((arr < 8).mean() * 100)
        ys, xs = np.where(arr > 40)
        bw, bh = int(xs.max() - xs.min()), int(ys.max() - ys.min())
        x0 = i * cell_w
        d.text((x0 + 20, 18), os.path.basename(p), fill=(230, 230, 235))
        d.text((x0 + 20, 40), f"art bbox {bw}x{bh} (ratio {bw / bh:.2f}) · 透明 {trans:.1f}%",
               fill=(170, 170, 180))
        big = k.resize((sizes[0], sizes[0]), Image.LANCZOS)
        sheet.paste(big, (x0 + 20, 70), big)
        yy = 70
        for s in sizes[1:]:
            sm = k.resize((s, s), Image.LANCZOS)
            sheet.paste(sm, (x0 + 40 + sizes[0], yy), sm)
            d.text((x0 + 40 + sizes[0], yy + s + 2), f"{s}px", fill=(170, 170, 180))
            yy += s + 30
        print(f"{os.path.basename(p)}: art bbox {bw}x{bh} ratio={bw / bh:.2f} 透明={trans:.1f}%")
    sheet.save(out_path)
    print("saved", out_path)


def main() -> int:
    ap = argparse.ArgumentParser(description="绿幕视频 → X3 聊天表情透明循环 GIF + 静态 icon")
    ap.add_argument("--still", metavar="PNG",
                    help="静态表情模式：给一张绿幕静帧，抠透明后打成**不动的 GIF**（2 帧同画面）+256 icon。"
                         "Emoticons 的 Res 字段只认 Res/UI/Gif/<名>.bytes，现役 22 个全是动图、"
                         "没有纯静态先例，所以静态件也必须走 GIF 容器，不能直接塞 PNG。"
                         "解码器 UniGifDecoder.cs:42 的守卫是 Count>0，单帧合法；用 2 帧同画面更保险")
    ap.add_argument("--preview", nargs="+", metavar="PNG",
                    help="选版模式：给若干绿幕候选静帧，抠透明后按实际落库尺寸(256/160/96)"
                         "并排出对照图，不做视频。与 --in 互斥；配 --outdir 用")
    ap.add_argument("--in", dest="inp", help="绿幕源视频 mp4")
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--name", help="资源名（=DK 去前缀），如 AnnivCake01。--preview 模式下可省")
    ap.add_argument("--frames", type=int, default=16, help="GIF 目标帧数（12-16）")
    ap.add_argument("--size", type=int, default=160, help="GIF 边长")
    ap.add_argument("--icon-size", type=int, default=256)
    ap.add_argument("--icon-frame", type=int, default=-1,
                    help="用第几帧出静态 icon（-1=自动取最不透明/信息量最大的一帧）")
    ap.add_argument("--fps-out", type=float, default=12.0)
    ap.add_argument("--alpha-th", type=int, default=128)
    ap.add_argument("--hue", type=float, default=120.0)
    ap.add_argument("--tol", type=float, default=45.0)
    ap.add_argument("--sat", type=float, default=0.30)
    ap.add_argument("--soft", type=float, default=18.0)
    ap.add_argument("--motion-floor", type=float, default=0.6,
                    help="滑窗动量门槛＝全片帧间平均差×本值（默认0.6）。源片循环性差时可下调"
                         "（如0.3）换取更小接缝——但低于0.2基本等于放弃动量约束，会选中静止段")
    ap.add_argument("--window", type=int, nargs=2, metavar=("S", "E"), default=None,
                    help="手动指定循环段起止帧（含），跳过自动滑窗。自动滑窗挑到静止段/动作被切掉时用（2026-10-20 黑五克里斯塔尔：源片整体动量低，自动窗口全判废片）")
    ap.add_argument("--keep-frames", action="store_true", default=True)
    a = ap.parse_args()

    os.makedirs(a.outdir, exist_ok=True)

    if a.preview:
        preview_sheet(a.preview,
                      os.path.join(a.outdir, f"_候选对照_实际尺寸{('_' + a.name) if a.name else ''}.png"),
                      hue=a.hue, tol=a.tol, sat=a.sat, soft=a.soft)
        return 0
    if a.still:
        if not a.name:
            ap.error("--still 模式需要 --name")
        k = soft_chroma_key(Image.open(a.still), a.hue, a.tol, a.sat, a.soft)
        w, h = k.size
        if w != h:
            m = min(w, h)
            k = k.crop(((w - m) // 2, (h - m) // 2, (w - m) // 2 + m, (h - m) // 2 + m))
        icon = k.resize((a.icon_size, a.icon_size), Image.LANCZOS)
        icon_path = os.path.join(a.outdir, f"icon_global_{a.name}.png")
        icon.save(icon_path)
        small = [k.resize((a.size, a.size), Image.LANCZOS)] * 2   # 2 帧同画面
        gif_path = os.path.join(a.outdir, f"{a.name}.gif")
        build_gif(small, gif_path, 500, a.alpha_th)
        bytes_path = os.path.join(a.outdir, f"{a.name}.bytes")
        shutil.copyfile(gif_path, bytes_path)
        v = verify_gif(gif_path)
        print("\n===== 验收（静态件）=====")
        print(f"  尺寸        : {v['size']}            {'OK' if v['size'] == (a.size, a.size) else 'NG'}")
        print(f"  帧数        : {v['frames']}  (2 帧同画面 = 视觉静止)")
        print(f"  bg==trans   : {v['bg_eq_trans']} (bg={v['bg_index']} trans={v['trans_index']})"
              f"   {'OK' if v['bg_eq_trans'] else 'NG ← 游戏里会显灰底'}")
        print(f"  文件大小    : {v['bytes'] / 1024:.0f} KB")
        print(f"  透明占比    : {float((np.asarray(icon.getchannel('A')) < 8).mean() * 100):.1f}%")
        print(f"\n  GIF   : {gif_path}\n  bytes : {bytes_path}\n  icon  : {icon_path}")
        return 0

    if not a.inp or not a.name:
        ap.error("非 --preview / --still 模式下 --in 和 --name 都是必填")

    info = probe(a.inp)
    print(f"[src] {info['width']}x{info['height']} fps={info['fps']:.2f} "
          f"dur={float(info.get('duration', 0)):.2f}s")

    work = tempfile.mkdtemp(prefix="emote_")
    try:
        allf = extract_all_frames(a.inp, work)
        print(f"[frames] extracted {len(allf)}")

        if a.window:
            s, e = a.window
            e = min(e, len(allf) - 1)
            _t = [_small(Image.open(allf[i])) for i in range(s, e + 1)]
            seam = float(np.abs(_t[0] - _t[-1]).mean())
            mot = float(np.mean([np.abs(_t[i] - _t[i + 1]).mean() for i in range(len(_t) - 1)]))
        else:
            s, e, seam, mot = find_best_loop(allf, a.frames, a.motion_floor)
        print(f"[loop] best window frames {s}..{e} (len={e - s + 1}) "
              f"seam={seam:.2f} motion={mot:.2f}")

        idx = np.linspace(s, e, a.frames).round().astype(int).tolist()
        rgba = []
        for i in idx:
            im = Image.open(allf[i])
            k = soft_chroma_key(im, a.hue, a.tol, a.sat, a.soft)
            # 正方形化（源片若非 1:1 则中心裁）
            w, h = k.size
            if w != h:
                m = min(w, h)
                k = k.crop(((w - m) // 2, (h - m) // 2, (w - m) // 2 + m, (h - m) // 2 + m))
            rgba.append(k)

        hi = [np.asarray(f.getchannel("A"), dtype=np.float32).mean() for f in rgba]
        icon_i = int(np.argmax(hi)) if a.icon_frame < 0 else a.icon_frame
        icon = rgba[icon_i].resize((a.icon_size, a.icon_size), Image.LANCZOS)
        icon_path = os.path.join(a.outdir, f"icon_global_{a.name}.png")
        icon.save(icon_path)
        print(f"[icon] frame#{icon_i} → {icon_path} {icon.size} "
              f"transparent={float((np.asarray(icon.getchannel('A')) < 8).mean() * 100):.1f}%")

        small = [f.resize((a.size, a.size), Image.LANCZOS) for f in rgba]

        if a.keep_frames:
            fd = os.path.join(a.outdir, f"_frames_{a.name}")
            os.makedirs(fd, exist_ok=True)
            for i, f in enumerate(small):
                f.save(os.path.join(fd, f"{i:02d}.png"))

        # ☠ 必出：16 帧平铺检查图。数字指标全绿也可能是废片——
        # 「道具脱手/主体漂移/穿帮」这类硬伤只有逐帧看图才发现（2026-09-07 凌霜香槟杯飞了实证：
        # 六项验收全 OK，杯子却有一半帧不在手里）。**交付前必须开这张图看。**
        cols = 8
        rows_n = (len(small) + cols - 1) // cols
        sheet = Image.new("RGB", (a.size * cols, a.size * rows_n), (40, 40, 50))
        for i, f in enumerate(small):
            sheet.paste(f, ((i % cols) * a.size, (i // cols) * a.size), f)
        strip = os.path.join(a.outdir, f"_帧检查_{a.name}.png")
        sheet.save(strip)
        print(f"[frames] 逐帧检查图 → {strip}  ⚠ 交付前必须开图看（指标查不出道具脱手/主体漂移）")

        gif_path = os.path.join(a.outdir, f"{a.name}.gif")
        build_gif(small, gif_path, int(round(1000.0 / a.fps_out)), a.alpha_th)
        bytes_path = os.path.join(a.outdir, f"{a.name}.bytes")
        shutil.copyfile(gif_path, bytes_path)

        v = verify_gif(gif_path)
        d_seam = float(np.abs(_small(small[0]) - _small(small[-1])).mean())
        d_step = float(np.mean([np.abs(_small(small[i]) - _small(small[i + 1])).mean()
                                for i in range(len(small) - 1)]))

        print("\n===== 验收 =====")
        print(f"  尺寸        : {v['size']}            {'OK' if v['size'] == (a.size, a.size) else 'NG'}")
        print(f"  帧数        : {v['frames']}")
        print(f"  bg==trans   : {v['bg_eq_trans']} (bg={v['bg_index']} trans={v['trans_index']})"
              f"   {'OK' if v['bg_eq_trans'] else 'NG ← 游戏里会显灰底'}")
        print(f"  文件大小    : {v['bytes'] / 1024:.0f} KB      "
              f"{'OK' if 60 <= v['bytes'] / 1024 <= 400 else 'WARN 偏离现役带宽 100-270KB'}")
        print(f"  首尾循环差  : {d_seam:.2f}        {'OK' if d_seam < 8 else 'NG 接缝会跳'}")
        print(f"  帧间平均差  : {d_step:.2f}        "
              f"{'OK' if d_step > 1.5 else 'NG 几乎没动 = 废片'}")
        print(f"\n  GIF   : {gif_path}\n  bytes : {bytes_path}\n  icon  : {icon_path}")
        return 0
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
