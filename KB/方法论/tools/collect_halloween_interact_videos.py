# -*- coding: utf-8 -*-
"""万圣两款至尊皮 · 互动视频定稿归档：从 GRFal 返图台账拷到 KB，统一命名、去音轨，抽首帧（未解锁首帧候选）和 6 格联系表。
用法: python collect_halloween_interact_videos.py   （换了定稿版本就改下面 PICKS 重跑）"""
import os, shutil, subprocess, tempfile
from PIL import Image

G = r"C:\ADHD_agent\GRFal返图台账"
OUT = r"C:\ADHD_agent\KB\产出-本地化与美术\X3\万圣至尊首帧候选_20260909\互动视频_FINAL"
FF = r"C:\Users\linkang\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1.1-full_build\bin"
FFMPEG, FFPROBE = os.path.join(FF, "ffmpeg.exe"), os.path.join(FF, "ffprobe.exe")

# (输出名, 源相对路径[, 尾帧定格秒数])  定格=最后一帧 clone 补 N 秒（09-23 用户：夜玫瑰互动「结束得太快」，定格约 2s；同日改 1s：「2s太长了」；再改：只有互动3定格，互动1/2不定格）
PICKS = [
    ("夜玫瑰至尊_互动1_拦路递花_10s.mp4", r"20260918\20260918-174000-nrVideoI1F10v2\NightroseInteractive1_Seedance_WingBlock_RoseOffer_10s_v2.mp4"),
    ("夜玫瑰至尊_互动2_侵略性的吻_10s.mp4", r"20260918\20260918-151500-nrVideoF2\NightroseInteractive2_Seedance_AggressiveKiss_v2_noaudio.mp4"),
    ("夜玫瑰至尊_互动3_蕾丝私密_轻咬唇_16s.mp4", r"20260918\20260918-172000-nrVideoI3F15v2\NightroseInteractive3_Seedance_LaceIntimateLipBite_15s_v2.mp4", 1),
    ("阿迪娜至尊_互动1_沙发邀约_10s.mp4", r"20260923\20260923-114500-ad1a\AdinaSupremeI1_SofaInvite_10s.mp4"),
    ("阿迪娜至尊_互动2_壁炉赠送_10s.mp4", r"20260923\20260923-163001-ad2c\AdinaSupremeI2_FiresideGift_10s.mp4"),
    ("阿迪娜至尊_互动3_床沿卸甲之吻_15s.mp4", r"20260923\20260923-181500-ad3i\AdinaSupremeI3_BedsideUndressKiss_15s_v5.mp4"),
]


def dur(p):
    r = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True)
    return float(r.stdout.strip())


def frame(p, t, out):
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-ss", "%.2f" % t, "-i", p, "-frames:v", "1", out], check=True)


os.makedirs(OUT, exist_ok=True)
for pick in PICKS:
    name, rel = pick[0], pick[1]
    hold = pick[2] if len(pick) > 2 else 0
    src = os.path.join(G, rel)
    dst = os.path.join(OUT, name)
    if hold:
        # 尾帧定格要重编码：高码率 crf14，避免进包再压时二次损失明显
        subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", src, "-an",
                        "-vf", "tpad=stop_mode=clone:stop_duration=%g" % hold,
                        "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p",
                        "-movflags", "+faststart", dst], check=True)
    else:
        # 统一去音轨、不重编码
        subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", src, "-c", "copy", "-an", dst], check=True)
    stem = os.path.splitext(name)[0]
    frame(dst, 0, os.path.join(OUT, stem + "_首帧.png"))
    d = dur(dst)
    tmp = tempfile.mkdtemp()
    tiles = []
    for i in range(6):
        fp = os.path.join(tmp, "%d.png" % i)
        frame(dst, min(d - 0.1, d * i / 5), fp)
        tiles.append(Image.open(fp).convert("RGB").resize((270, 480)))
    sheet = Image.new("RGB", (270 * 6, 480), (20, 20, 20))
    for i, t in enumerate(tiles):
        sheet.paste(t, (270 * i, 0))
    sheet.save(os.path.join(OUT, stem + "_帧检查6格.jpg"), quality=85)
    shutil.rmtree(tmp)
    print("ok", name, "%.1fs" % d)
