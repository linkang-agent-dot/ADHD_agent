# -*- coding: utf-8 -*-
"""一条成片 L1 验证片：对口型窗口塞回原片 + QTE1 等待往返循环 + 光圈提示 + 成功反应声 + 字幕。
用法：python build_demo.py <ZH|EN> <对口型后的窗口mp4> <输出mp4>
时间线：L1 原片 0→15s（3.6~8.0s 换成对口型窗口）→ 等待段 13.5~15s 往返循环 LOOPS 次（叠长按光圈+提示）
        → 「成功」：正放回到末帧 + 反应声/环境声 → 停 1.2s 淡出（后面接 L2，本次不出）。
音频：Seedance 自带音轨整条丢弃（带背景乐、声音不是豆包阿米娜），换成豆包台词 + 我们的 BGM（说话轻压）+ 反应声。
"""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
L1 = os.path.join(os.path.dirname(HERE), "L1.mp4")
B = r"C:\ADHD_agent\KB\产出-本地化与美术\X3\钓鱼_阿米娜钓鱼大师_20261106\落地进游戏_20261110"
SND = os.path.join(B, "五语新造型", "声音")
BGM = os.path.join(SND, "heroclub_qte_bgm_amina_sunset_doubao_src.mp3")
REACT = os.path.join(SND, "heroclub_qte_react_amina_softlaugh_doubao_a.mp3")
AMB = os.path.join(SND, "heroclub_qte_amb_amina_boat_cloth_doubao_src.mp3")
FONT_B, FONT_R = r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\msyh.ttc"
W0, W1 = 3.6, 8.0            # 对口型窗口
LINE_AT = W0 + 0.4           # 台词起点
WAIT0, WAIT1, LOOPS = 13.5, 15.0, 2
TXT = {"ZH": {"name": "阿米娜", "line": "偷看多久啦？嗯？", "player": "从你坐下就在看了。", "qte": "长按 · 扶住她的腰",
              "audio": os.path.join(HERE, "win_ZH.wav")},
       "EN": {"name": "Amina", "line": "How long have you been watching? Hm?", "player": "Since the moment you sat down.",
              "qte": "Hold · Steady her waist", "audio": os.path.join(HERE, "win_EN.wav")}}


def run(cmd):
    subprocess.run(cmd, check=True)


def sub_png(text, out, speaker=None):
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    W, H = 720, 1280
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ft = ImageFont.truetype(FONT_R, 30); tw = d.textlength(text, font=ft); ty = int(H * 0.655)
    if speaker:
        fn = ImageFont.truetype(FONT_B, 24); nx = max(40, int(W / 2 - max(tw, 260) / 2) - 20)
        d.text((nx, ty - 46), speaker, font=fn, fill=(232, 199, 122, 255))
        d.line([(nx, ty - 12), (nx + 240, ty - 12)], fill=(232, 199, 122, 170), width=2)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text(((W - tw) / 2 + 1, ty + 2), text, font=ft, fill=(0, 0, 0, 200))
    im = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3)), im)
    ImageDraw.Draw(im).text(((W - tw) / 2, ty), text, font=ft, fill=(255, 255, 255, 255) if speaker else (214, 226, 240, 255))
    im.save(out)


def qte_png(label, out, x=0.62, y=0.82):
    from PIL import Image, ImageDraw, ImageFont
    W, H = 720, 1280
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT_B, 30)
    cx, cy = x * W, y * H
    for r, a in ((72, 90), (58, 255)):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 236, 180, a), width=6)
    d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=(255, 236, 180, 230))
    tw = d.textlength(label, font=f); tx, ty = cx - 40, cy - 112
    d.rounded_rectangle([tx - tw / 2 - 16, ty - 24, tx + tw / 2 + 16, ty + 24], 22, fill=(0, 0, 0, 140))
    d.text((tx - tw / 2, ty - 20), label, font=f, fill=(255, 255, 255, 255))
    im.save(out)


def main():
    lang, win, out = sys.argv[1], sys.argv[2], sys.argv[3]
    global W1
    nfr = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-count_frames", "-show_entries", "stream=nb_read_frames",
                              "-of", "csv=p=0", win], capture_output=True, text=True).stdout.strip())
    W1 = W0 + nfr / 24      # ☠latentsync 只回 16 帧整倍数（4.4s 进→96 帧出）且标 25fps：按 24fps 逐帧还原，剩余用原片补
    T = TXT[lang]; tmp = os.path.join(HERE, f"_tmp_{lang}"); os.makedirs(tmp, exist_ok=True)
    enc = ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-r", "24", "-an"]
    a = os.path.join(tmp, "a.mp4"); c = os.path.join(tmp, "c.mp4"); w = os.path.join(tmp, "w.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-i", L1, "-t", f"{W0}", *enc, a])
    run(["ffmpeg", "-v", "error", "-y", "-i", win, "-vf", "setpts=N/24/TB,scale=720:1280", "-r", "24", *enc, w])
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{W1}", "-i", L1, *enc, c])
    seg = os.path.join(tmp, "wait.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{WAIT0}", "-i", L1, *enc, seg])
    pp = os.path.join(tmp, "pingpong.mp4")      # 往返：倒放回等待起点 → 正放到末帧，循环 LOOPS 次
    run(["ffmpeg", "-v", "error", "-y", "-i", seg, "-filter_complex", "[0:v]split[f][r0];[r0]reverse[r];[r][f]concat=n=2:v=1[v]", "-map", "[v]", *enc, pp])
    hold = os.path.join(tmp, "hold.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-i", L1, "-vf", "select=eq(n\\,360)", "-vsync", "0", "-frames:v", "1", os.path.join(tmp, "last.png")])
    run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", "1.2", "-i", os.path.join(tmp, "last.png"), "-vf", "scale=720:1280,fps=24,fade=t=out:st=0.6:d=0.6", *enc, hold])
    parts = [a, w, c] + [pp] * LOOPS + [hold]
    lst = os.path.join(tmp, "list.txt"); open(lst, "w", encoding="utf-8").write("".join(f"file '{p}'\n" for p in parts))
    base = os.path.join(tmp, "base.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, *enc, base])
    dur = lambda f: float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
    total = dur(base); wait_start = 15.0 - (WAIT1 - WAIT0); loop_end = 15.0 + LOOPS * dur(pp)   # 等待段在原片 13.5s 起；循环结束=成功
    succ = loop_end
    # 叠层：字幕 / 玩家句 / QTE（等待段起到成功）
    s1, s2, q = [os.path.join(tmp, n) for n in ("s1.png", "s2.png", "q.png")]
    sub_png(T["line"], s1, T["name"]); sub_png(T["player"], s2); qte_png(T["qte"], q)
    dline = dur(T["audio"])  # 窗口音频总长 4.4（台词在其中）
    vid = os.path.join(tmp, "v.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-i", base, "-loop", "1", "-i", s1, "-loop", "1", "-i", s2, "-loop", "1", "-i", q, "-filter_complex",
         f"[0:v][1:v]overlay=0:0:enable='between(t,{LINE_AT:.2f},{W1 - 0.3:.2f})'[a];"
         f"[a][2:v]overlay=0:0:enable='between(t,{W1 + 0.2:.2f},{W1 + 2.2:.2f})'[b];"
         f"[b][3:v]overlay=0:0:enable='between(t,{wait_start + 0.3:.2f},{succ:.2f})'[v]",
         "-map", "[v]", "-t", f"{total:.3f}", *enc, vid])
    ms_line, ms_s = int(W0 * 1000), int(succ * 1000)
    duck = f"if(between(t,{LINE_AT - 0.3:.2f},{W0 + 4.4:.2f}),0.7,1)"
    mix = os.path.join(tmp, "mix.wav")
    run(["ffmpeg", "-v", "error", "-y", "-i", T["audio"], "-i", BGM, "-i", REACT, "-i", AMB, "-filter_complex",
         f"[0:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms_line}|{ms_line}[l];"
         f"[1:a]aresample=48000,aformat=channel_layouts=stereo,aloop=loop=-1:size=2e9,atrim=0:{total:.3f},volume='{duck}':eval=frame,volume=0.22,"
         f"afade=t=in:d=0.8,afade=t=out:st={total - 1.0:.2f}:d=1[bg];"
         f"[2:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms_s}|{ms_s}[r];"
         f"[3:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:2,afade=t=out:st=1.3:d=0.7,adelay={ms_s}|{ms_s},volume=2.0[m];"
         f"[l][bg][r][m]amix=inputs=4:duration=longest:normalize=0,atrim=0:{total:.3f},loudnorm=I=-20:TP=-1.5:LRA=11[o]",
         "-map", "[o]", "-ar", "48000", mix])
    run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out])
    print(out, "total", round(total, 2), "wait_loop", round(wait_start, 2), "→ success", round(succ, 2))


if __name__ == "__main__":
    main()
