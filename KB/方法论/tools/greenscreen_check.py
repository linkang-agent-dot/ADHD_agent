# -*- coding: utf-8 -*-
"""greenscreen_check.py — 抠背景之前先验源片是不是「真绿幕」

为什么要这个（2026-08-26 凌霜至尊案实证）：
  AI 出的所谓「绿幕」经常是低饱和淡薄荷绿。实测同一角色两版源片：
    #7CB986 饱和度 33%  → 色键完全失效（背景 alpha 仍 241，等于没抠）
                           被迫回退 AI 抠像(veed/birefnet)，而 AI 抠像会把薄纱/光效抠成实心，
                           birefnet 更是直接删掉近八成金色光环。全帧半透明像素只剩 2~4%。
    #0ED20D 饱和度 94%  → chroma 色键干净：纯绿区 alpha 均值 4.5、残绿 0.19%、
                           光环镂空完整、薄纱真半透明（全帧半透明 14.8%，非绿区 20.9%）。
  => 半透明抠不出来，十有八九不是抠像档位选错，是**源片根本不是绿幕**。花钱抠之前先跑这个。

判据：背景饱和度 ≥80% 且色相在 100~150°（绿）或 200~250°（蓝）才算合格幕布。
  合格 → 用 chroma 色键（零 API 成本，且是唯一能给出真半透明的路子）
  不合格 → 要么重出源片（prompt 钉死 `isolated on solid chroma green #00B140`），
           要么认了用 AI 抠像（veed），但**半透明一定会被压成实心**，别指望。

用法：
  python greenscreen_check.py <图片或视频> [更多文件...]
  视频默认抽 3 帧（首/中/尾）取样，加 --frames N 改。
"""
import colorsys
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

PATCH = 60          # 四角取样方块边长
SAT_MIN = 0.80      # 合格幕布最低饱和度
HUE_BANDS = ((100, 150, "绿"), (200, 250, "蓝"))


def corner_sample(img):
    """取四角 PATCH×PATCH 像素当背景样本（角落最不可能是主体）。"""
    a = np.asarray(img.convert("RGB")).astype(int)
    h, w, _ = a.shape
    p = min(PATCH, h // 4, w // 4)
    return np.concatenate([
        a[0:p, 0:p].reshape(-1, 3), a[0:p, w - p:w].reshape(-1, 3),
        a[h - p:h, 0:p].reshape(-1, 3), a[h - p:h, w - p:w].reshape(-1, 3),
    ])


def judge(rgb):
    r, g, b = [c / 255.0 for c in rgb]
    hue, sat, val = colorsys.rgb_to_hsv(r, g, b)
    hue_deg = hue * 360
    band = next((n for lo, hi, n in HUE_BANDS if lo <= hue_deg <= hi), None)
    ok = band is not None and sat >= SAT_MIN
    return hue_deg, sat, val, band, ok


def frames_from_video(path, n):
    out = []
    tmp = tempfile.mkdtemp(prefix="gschk_")
    try:
        dur = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", path],
            capture_output=True, text=True).stdout.strip()
        dur = float(dur) if dur else 1.0
    except Exception:
        dur = 1.0
    for i in range(n):
        ts = dur * (i + 0.5) / n
        fp = os.path.join(tmp, "f%d.png" % i)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "%.3f" % ts,
                        "-i", path, "-vframes", "1", fp], capture_output=True)
        if os.path.exists(fp):
            out.append(fp)
    return out


def check(path, nframes):
    ext = os.path.splitext(path)[1].lower()
    paths = frames_from_video(path, nframes) if ext in (
        ".mp4", ".mov", ".webm", ".mkv", ".avi") else [path]
    if not paths:
        print("  ✗ 读不出帧: %s" % path)
        return False
    samples = np.concatenate([corner_sample(Image.open(p)) for p in paths])
    mean = samples.mean(axis=0)
    hue, sat, val, band, ok = judge(mean)
    print("  背景 #%02X%02X%02X  色相%.0f° 饱和度%.0f%% 明度%.0f%%  %s"
          % (int(mean[0]), int(mean[1]), int(mean[2]), hue, sat * 100, val * 100,
             ("[%s幕]" % band) if band else "[非幕布色相]"))
    if ok:
        print("  ✅ 合格幕布 → 用 chroma 色键：")
        print('     call_grfal.py --tool video_remove_background '
              '--params \'{"model":"chroma","key_color":"auto",'
              '"export_platform":"sbs","export_quality":12}\' --file video_path=<片>')
    else:
        why = "饱和度只有 %.0f%%（需 ≥%.0f%%）" % (sat * 100, SAT_MIN * 100)
        if band is None:
            why = "色相 %.0f° 不在绿/蓝幕区间" % hue
        print("  ❌ 不是真幕布：%s" % why)
        print("     → 重出源片，prompt 钉死 `isolated on solid chroma green #00B140`；")
        print("     → 或认了走 AI 抠像 model=veed，但薄纱/光效会被压成实心，别指望半透明。")
    return ok


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    n = 3
    if "--frames" in sys.argv:
        n = int(sys.argv[sys.argv.index("--frames") + 1])
    if not args:
        print(__doc__)
        return 2
    allok = True
    for p in args:
        print(os.path.basename(p))
        allok &= check(p, n)
    return 0 if allok else 1


if __name__ == "__main__":
    sys.exit(main())
