# -*- coding: utf-8 -*-
"""星璃 104404 / 艾琳娜 104703 四语嘴型成片（用户 11-16「艾琳娜的也要出多语言的嘴型成片」「都要出」）。
步骤: submit → fetch → build（x3_lipsync_patch 贴回原片）→ 输出 <成片名>_{lang}.mp4（播放器按语种自动选）。
段规划（全部 1.92s=25fps 48 帧，video_avatar 输出帧数向下取整到 16 倍数；起点对齐原片 24fps 帧；不越过下一 QTE 停点）。
用法: python lipsync_batch.py submit|fetch|build
"""
import json, os, subprocess, sys, io, re, urllib.request, ssl
K = r"C:\ADHD_agent\KB\产出-本地化与美术\X3\11月至尊层3QTE_20261110"
WD = r"D:\KB_录屏过程稿\产出-本地化与美术\X3\11月至尊层3QTE_20261110\多语嘴型_20261116"
VID = r"C:\x3-project\client\Assets\Res\Video\HeroClubVideo"
CALL = os.path.expanduser('~/.claude/skills/grfal-api/scripts/call_grfal.py')
PATCH = r"C:\ADHD_agent\KB\方法论\tools\x3_lipsync_patch.py"
SEG = 1.92
CH = {
 "xingli": {"video": "RoleF1044_104404_interact_intimate_qte.mp4", "gv": K + r"\星璃_104404\声音\台词_豆包克隆\多语言\game_voice",
            "lines": [("01", 1.48, 26, "180,180,540,560"), ("02", 8.064, 171, "120,250,420,540"), ("03", 13.934, 308, "100,300,440,620")]},
 "elina":  {"video": "RoleF1047_104703_interact_intimate_qte.mp4", "gv": K + r"\艾琳娜_104703\声音\台词_豆包克隆\多语言\game_voice",
            "lines": [("01", 2.3, 53, "100,250,440,600"), ("02", 16.303, 390, "60,200,420,560")]},
}
LANGS = ["en", "ru", "de", "fr"]
os.makedirs(WD, exist_ok=True)
jp = os.path.join(WD, "jobs.json")
jobs = json.load(io.open(jp, encoding="utf-8")) if os.path.exists(jp) else {}
save = lambda: io.open(jp, "w", encoding="utf-8").write(json.dumps(jobs, indent=1))
mode = sys.argv[1]
for ch, c in CH.items():
    for n, t, f0, box in c["lines"]:
        s0 = f0 / 24
        seg = os.path.join(WD, f"{ch}_seg{n}.mp4")
        if mode == "submit" and not os.path.exists(seg):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s0:.4f}", "-i", os.path.join(VID, c["video"]), "-t", f"{SEG}",
                            "-an", "-c:v", "libx264", "-crf", "12", "-r", "24", "-pix_fmt", "yuv420p", seg], check=True)
        for lang in LANGS:
            name = f"{ch}_{lang}_{n}"
            aud = os.path.join(WD, name + ".wav"); out = os.path.join(WD, name + "_lip.mp4")
            if mode == "submit" and name not in jobs:
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(c["gv"], lang, f"line_{n}.ogg"), "-af",
                                f"adelay={int(round((t - s0) * 1000))},apad=whole_dur={SEG}", "-t", f"{SEG}", "-ar", "48000", "-ac", "1", aud], check=True)
                r = subprocess.run([sys.executable, CALL, "--tool", "video_avatar", "--params", "{}", "--file", "video_path=" + seg,
                                    "--file", "audio_path=" + aud, "--submit-only"], capture_output=True, text=True, encoding="utf-8", errors="replace")
                m = re.search(r"video_avatar_[0-9a-f]+_\d+", r.stdout + r.stderr); jobs[name] = m.group(0) if m else None; save()
                print("submit", name, jobs[name])
            elif mode == "fetch" and jobs.get(name) and not os.path.exists(out):
                r = subprocess.run([sys.executable, CALL, "--check-task", jobs[name]], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
                u = re.findall(r"https://[^\s\"]+\.mp4", r)
                if u:
                    open(out, "wb").write(urllib.request.urlopen(urllib.request.Request(u[0], headers={"User-Agent": "x"}), context=ssl.create_default_context()).read())
                    print("ok", name)
                else:
                    st = re.search(r'"status"\s*:\s*"(\w+)"', r); print("..", name, st.group(1) if st else r[-150:])
if mode == "build":
    for ch, c in CH.items():
        for lang in LANGS:
            args = [sys.executable, PATCH, os.path.join(VID, c["video"]), os.path.join(WD, c["video"].replace(".mp4", f"_{lang}.mp4"))]
            for n, t, f0, box in c["lines"]:
                vd = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                           os.path.join(c["gv"], lang, f"line_{n}.ogg")], capture_output=True, text=True).stdout)
                # 只在台词时间窗贴回（ogg 自带 0.08s 前导静音）：窗外是 QTE 定格帧/闭嘴表情，别动
                args += ["--patch", f"{f0/24:.6f}|{os.path.join(WD, f'{ch}_{lang}_{n}_lip.mp4')}|{box}|{t + 0.04:.3f}|{t + vd + 0.1:.3f}"]
            print(ch, lang); r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace"); print(r.stdout[-900:], r.stderr[-300:])
