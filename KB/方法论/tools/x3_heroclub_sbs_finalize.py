# -*- coding: utf-8 -*-
r"""女仆俱乐部互动视频：绿幕源片 → 本地色键 → SBS 1620×1080/30fps（左彩右白模）→ 工程压缩。

为什么本地抠不用 GRFal chroma：2026-10-09 琥珀 idle 实测，服务端 chroma 一支 ~8 分钟且禁并发（输出按源片 hash
命名会互相覆盖）；本地 ffmpeg chromakey+despill 几秒一支、可并行，且身体内部 alpha 更实（服务端版内部有麻点、
发丝有白边）。两者 alpha 平均差 1.1。前提：源片必须是纯绿幕（先过 greenscreen_check.py）。

规格对齐现役 HeroClubVideo：每半 810×1080（源片 3:4 等比缩放）、无音轨；左半彩色已预乘到黑底。
☠ 帧率：成片是 30fps 不是现役那批的 24fps——.githooks/video_policy.json `sbs_min_fps=30`
   （Unity VideoPlayer 循环时 <30fps 回跳那帧 frame=-1），别改回 24。
☠ 编码一次到位，不再二次过 compress_video.py：本机主仓那份是旧版且不设 level，libx264 会自动标 L5.0；
   现役件统一 High@L4.0 refs1（X3NEW-3578 低端机解码事故后全仓归一）。policy 只硬卡宏块≤8192/单边≤1920，不卡 level。
键色自动取源片首帧四角均值。

用法: python x3_heroclub_sbs_finalize.py <绿幕源片.mp4> <输出_sbs.mp4> [--trim A,B] [--sim 0.13] [--blend 0.06] [--no-compress] [--half 810x1080]
  --half WxH  每半尺寸（2026-10-09 加）：俱乐部 810x1080；英雄皮肤展示 SBS 608x1080（9:16 源片，现役 frost_skin02_entrance_sbs 同规格）
  --trim A,B  只取第 A..B 帧（含），用于 idle 循环挑首尾最接近的帧对
"""
import argparse, os, subprocess, sys
import cv2, numpy as np

FFDIR = r"C:\x3-project\client\Tools\VideoTools"
FFMPEG = os.path.join(FFDIR, "ffmpeg", "ffmpeg.exe")
COMPRESS = os.path.join(FFDIR, "compress_video.py")


def key_color(src):
    ok, f = cv2.VideoCapture(src).read()
    if not ok:
        sys.exit("读不到源片首帧")
    h, w = f.shape[:2]; k = 24
    px = np.concatenate([f[:k, :k], f[:k, -k:], f[-k:, :k], f[-k:, -k:]]).reshape(-1, 3).mean(0)
    b, g, r = [int(round(x)) for x in px]
    if g >= max(r, b) + 60:
        return f"0x{r:02X}{g:02X}{b:02X}", "green"
    if min(r, b) >= g + 60:  # 品红幕（绿衣服角色用，避免衣服被抠）
        return f"0x{r:02X}{g:02X}{b:02X}", "magenta"
    sys.exit(f"四角不是绿幕/品红幕 (BGR={b},{g},{r})，先过 greenscreen_check.py")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("dst")
    ap.add_argument("--trim"); ap.add_argument("--sim", default="0.13"); ap.add_argument("--blend", default="0.06")
    ap.add_argument("--no-compress", action="store_true")
    ap.add_argument("--half", default="810x1080", help="每半尺寸 WxH；俱乐部视频 810x1080(3:4)，英雄皮肤展示 SBS(VideoRes/HeroSkin/*_entrance_sbs) 用 608x1080(9:16)")
    a = ap.parse_args()
    kc, scr = key_color(a.src)
    spill = ",despill=type=green" if scr == "green" else (",format=rgba,geq=r='r(X,Y)-0.8*max(0,min(r(X,Y),b(X,Y))-g(X,Y))':g='g(X,Y)':"
                                                              "b='b(X,Y)-0.8*max(0,min(r(X,Y),b(X,Y))-g(X,Y))':a='alpha(X,Y)',format=rgba")  # 品红去溢色
    pre = ""
    if a.trim:
        s, e = a.trim.split(",")
        pre = f"select=between(n\\,{s}\\,{e}),setpts=N/24/TB,"
    hw, hh = a.half.lower().split("x")
    fc = (f"[0:v]{pre}fps=24,scale={hw}:{hh}:flags=lanczos,chromakey={kc}:{a.sim}:{a.blend}{spill},split[c][m];"
          "[m]alphaextract[al];"
          "[c]format=rgba,geq=r='r(X,Y)*alpha(X,Y)/255':g='g(X,Y)*alpha(X,Y)/255':b='b(X,Y)*alpha(X,Y)/255':a=255[cc];"
          "[cc][al]hstack,format=yuv420p")
    # 一次编码到位（参数 = compress_video.py 的 crf28/slower/yuv420p/faststart + policy 的 SBS≥30fps
    # + 现役件同款 High@L4.0 refs1，见 X3NEW-3578：宏块≤8192/单边≤1920，1620x1080=6936 宏块合规）
    enc = ["-c:v", "libx264", "-crf", "28", "-preset", "slower", "-profile:v", "high", "-level", "4.0", "-refs", "1"]
    if a.no_compress:
        enc = ["-c:v", "libx264", "-crf", "14", "-preset", "slow"]
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", a.src, "-filter_complex", fc + ",fps=30",
                    "-an", *enc, "-pix_fmt", "yuv420p", "-movflags", "+faststart", a.dst], check=True)
    c = cv2.VideoCapture(a.dst)
    print(f"{os.path.basename(a.dst)} key={kc} {int(c.get(3))}x{int(c.get(4))} {c.get(5):.0f}fps "
          f"frames={int(c.get(7))} {os.path.getsize(a.dst)/1024:.0f}KB")


if __name__ == "__main__":
    main()
