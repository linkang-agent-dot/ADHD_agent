# -*- coding: utf-8 -*-
"""四语嘴型 Seedance 路线（用户 11-16 定 A：外语嘴型+人声都用 Seedance 原生，嘴声天然同步；中文版也是 Seedance 原生嘴型）。
每句：原片 [台词开始-0.3s, +4s] 作参考视频 + 豆包外语配音（前导 0.3s）作参考音频 → seadance25 视频编辑。
输出偏短 ⇒ setpts 拉回 96 帧与原片逐帧对齐；之后挑「说话段在下一 QTE 停点前说完」的那条，截它的人声做 ogg。
用法: python seedance_batch.py submit [draws=a,b] | fetch
"""
import json, os, subprocess, sys, io, re, urllib.request, ssl
K = r"C:\ADHD_agent\KB\产出-本地化与美术\X3\11月至尊层3QTE_20261110"
WD = r"D:\KB_录屏过程稿\产出-本地化与美术\X3\11月至尊层3QTE_20261110\多语嘴型_20261116\seedance"
VID = r"C:\x3-project\client\Assets\Res\Video\HeroClubVideo"
CALL = os.path.expanduser('~/.claude/skills/grfal-api/scripts/call_grfal.py')
LEAD, SEG = 0.3, 4.0
XL = json.load(io.open(K + r"\星璃_104404\声音\台词_豆包克隆\多语言\lines.json", encoding="utf-8"))
EL = {"en": {"L1": "...I've been waiting so long for you.", "L2": "...Don't go."}, "ru": {"L1": "...Я так долго тебя ждала.", "L2": "...Не уходи."},
      "de": {"L1": "...Ich habe so lange auf dich gewartet.", "L2": "...Geh nicht."}, "fr": {"L1": "...Je t'ai attendu si longtemps.", "L2": "...Ne pars pas."}}
LN = {"en": "英语", "ru": "俄语", "de": "德语", "fr": "法语"}
# (句号, 台词开始 t, 下一个 QTE 停点/必须说完的时刻)
CH = {"xingli": ("RoleF1044_104404_interact_intimate_qte.mp4", K + r"\星璃_104404\声音\台词_豆包克隆\多语言\game_voice", XL,
                 [("01", 1.48, 2.98), ("02", 8.064, 9.072), ("03", 13.934, 14.772)]),
      "elina": ("RoleF1047_104703_interact_intimate_qte.mp4", K + r"\艾琳娜_104703\声音\台词_豆包克隆\多语言\game_voice", EL,
                [("01", 2.3, 9.553), ("02", 16.303, 18.353)])}
# v2（同日第二轮）：Seedance 不听「X 秒开口」，实测总在段内 1.5–2.9s 开口 ⇒ 段改成「必须说完时刻前 4s」，
# 各语种台词时间按实际开口走（播放器 lines[].langT 覆盖），段内整段接回原片（盖住原中文开口处）。
# (句号, 段起点, 允许开口最早, 必须说完)；星璃 L1 段从 0 起（QTE①停点 1.4 之后才允许开口）。
V2 = {"xingli": {"01": (0.0, 1.45, 2.98), "02": (5.0833, 5.2, 9.05), "03": (10.7917, 10.9, 14.75)},
      "elina": {"02": (14.3333, 15.3, 18.33)}}
TXT2 = {("xingli", "en", "01"): "The stars were waiting for you", ("xingli", "de", "01"): "Die Sterne warteten auf dich"}
os.makedirs(WD, exist_ok=True)
jp = os.path.join(WD, "jobs.json")
jobs = json.load(io.open(jp, encoding="utf-8")) if os.path.exists(jp) else {}
save = lambda: io.open(jp, "w", encoding="utf-8").write(json.dumps(jobs, indent=1, ensure_ascii=False))
mode = sys.argv[1]; draws = (sys.argv[2] if len(sys.argv) > 2 else "a,b").split(",")
for ch, (video, gv, lines, segs) in CH.items():
    for n, t, must in segs:
        v2 = any(d in "cdef" for d in draws) and n in V2.get(ch, {})
        if any(d in "cdef" for d in draws) and not v2: continue
        if v2:
            s0, allow, must = V2[ch][n]
        else:
            f0 = int(round((t - LEAD) * 24)); s0 = f0 / 24; allow = t
        seg = os.path.join(WD, f"{ch}_seg{n}_4s{'_v2' if v2 else ''}.mp4")
        if mode == "submit" and not os.path.exists(seg):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s0:.4f}", "-i", os.path.join(VID, video), "-t", f"{SEG}",
                            "-an", "-c:v", "libx264", "-crf", "12", "-r", "24", "-pix_fmt", "yuv420p", seg], check=True)
        for lang in ["en", "ru", "de", "fr"]:
            txt = TXT2.get((ch, lang, n)) or lines[lang]["L" + str(int(n))].strip(". …").strip()
            lead = 1.6 if v2 else LEAD
            aud = os.path.join(WD, f"{ch}_{lang}_{n}_ref{'_v2' if v2 else ''}.wav")
            budget = must - t - 0.05
            for d in draws:
                name = f"{ch}_{lang}_{n}_{d}"
                if mode == "submit" and name not in jobs:
                    if not os.path.exists(aud):
                        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(gv, lang, f"line_{n}.ogg"), "-af",
                                        f"adelay={int(lead*1000)},apad=whole_dur={SEG}", "-t", f"{SEG}", "-ar", "48000", "-ac", "1", aud], check=True)
                    if v2:
                        prompt = (f"保持@Video 1 的画面、人物、动作、镜头运动、光影和画风完全不变（游戏动画角色，厚涂插画风），只修改她的嘴型和声音："
                                  f"整段只说一句话：在她脸正对镜头时，用{LN[lang]}以@Audio 1 的音色和语气轻声说「{txt}」，语速自然紧凑，"
                                  f"最晚在第 {must - s0 - 0.2:.1f} 秒前说完；其余时间嘴唇自然闭合、不说话、不出声。不要背景音乐，不要字幕，不要改变脸型和妆容。")
                    else:
                        prompt = (f"保持@Video 1 的画面、人物、动作、镜头运动、光影和画风完全不变（游戏动画角色，厚涂插画风），只修改她的嘴型和声音："
                              f"她在第 {LEAD:.1f} 秒立刻开口，用{LN[lang]}以@Audio 1 的音色和语气轻声说「{txt}」，语速自然紧凑，"
                              f"{budget:.1f} 秒内说完，说完嘴唇自然合上，其余时间不说话。不要背景音乐，不要字幕，不要改变脸型和妆容。")
                    prm = {"prompt": prompt, "model": "seadance25", "ref_types": "参考视频,参考音频", "duration": 4, "resolution": "720p",
                           "aspect_ratio": "9:16", "skip_prompt_enhance": True}
                    r = subprocess.run([sys.executable, CALL, "--tool", "generate_video", "--params", json.dumps(prm, ensure_ascii=False),
                                        "--file", "reference_images=" + seg, "--file", "reference_images=" + aud, "--submit-only"],
                                       capture_output=True, text=True, encoding="utf-8", errors="replace")
                    m = re.search(r"generate_video_[0-9a-f]+_\d+", r.stdout + r.stderr)
                    jobs[name] = {"task": m.group(0) if m else None, "s0": s0, "t": allow, "t_cn": t, "must": must, "text": txt, "seg": seg}; save()
                    print("submit", name, jobs[name]["task"] or (r.stdout + r.stderr)[-200:])
                elif mode == "fetch" and name in jobs and jobs[name]["task"]:
                    out = os.path.join(WD, name + ".mp4")
                    if os.path.exists(out): continue
                    r = subprocess.run([sys.executable, CALL, "--check-task", jobs[name]["task"]], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
                    u = re.findall(r"https://[^\s\"]+\.mp4", r)
                    if u:
                        open(out, "wb").write(urllib.request.urlopen(urllib.request.Request(u[0], headers={"User-Agent": "x"}), context=ssl.create_default_context()).read()); print("ok", name)
                    else:
                        st = re.search(r'"status"\s*:\s*"(\w+)"', r); print("..", name, st.group(1) if st else r[-150:].replace("\n", " "))
