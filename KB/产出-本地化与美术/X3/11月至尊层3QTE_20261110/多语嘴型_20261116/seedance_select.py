# -*- coding: utf-8 -*-
"""Seedance 四语嘴型：逐条体检 + 每句挑一条（配 seedance_batch.py）。
对每条输出：①按帧数比拉回 96 帧（setpts）+ 音频同比 atempo ②非脸区与原片逐帧差（对齐度）
③transcribe_audio 词级时间 → 换算成游戏时间的开口/说完 ④判：词对 + 说完 ≤ 停点 + 开口 ≥ 台词时间 t（ogg 只能往后垫静音）。
用法: python seedance_select.py  → 写 WD/select.json，打印每句选中/全不合格
"""
import json, os, subprocess, sys, io, re, unicodedata
import numpy as np, cv2
WD = r"D:\KB_录屏过程稿\产出-本地化与美术\X3\11月至尊层3QTE_20261110\多语嘴型_20261116\seedance"
CALL = os.path.expanduser('~/.claude/skills/grfal-api/scripts/call_grfal.py')
jobs = json.load(io.open(os.path.join(WD, "jobs.json"), encoding="utf-8"))
cache_p = os.path.join(WD, "asr_cache.json")
cache = json.load(io.open(cache_p, encoding="utf-8")) if os.path.exists(cache_p) else {}
norm = lambda s: re.sub(r"[^\w]", "", unicodedata.normalize("NFKD", s.lower().replace("ё", "е"))).replace("\u0301", "")

def frames(p):
    c = cv2.VideoCapture(p); F = []
    while True:
        ok, f = c.read()
        if not ok: break
        F.append(f.astype(np.int16))
    return F

res = {}
for name, j in sorted(jobs.items()):
    src = os.path.join(WD, name + ".mp4")
    if not os.path.exists(src): continue
    ch, lang, n, d = name.split("_")
    seg = j.get("seg") or os.path.join(WD, f"{ch}_seg{n}_4s.mp4")  # v2 段起点不同，必须跟 job 自己的 seg 比
    nb = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-count_frames", "-show_entries", "stream=nb_read_frames",
                             "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip())
    v96, a96 = os.path.join(WD, name + "_96.mp4"), os.path.join(WD, name + "_96.wav")
    k = 96 / nb
    if not os.path.exists(v96):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter:v", f"setpts=PTS*{k:.6f},fps=24", "-frames:v", "96", "-an",
                        "-c:v", "libx264", "-crf", "12", v96], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vn", "-af", f"atempo={1/k:.6f}", "-ar", "48000", "-ac", "1", a96], check=True)
    # 逐帧流式比（11-16 一次读全帧 int16 每条≈1GB，被系统以内存不足杀掉）
    ca, cb = cv2.VideoCapture(seg), cv2.VideoCapture(v96); bg = []; m = None
    while True:
        oa, fa = ca.read(); ob, fb = cb.read()
        if not (oa and ob): break
        if m is None:
            m = np.ones(fa.shape[:2], bool); m[150:600, 100:600] = False
        bg.append(float(cv2.absdiff(fa, fb).mean(2)[m].mean()))
    ca.release(); cb.release()
    if name not in cache:
        r = subprocess.run([sys.executable, CALL, "--tool", "transcribe_audio", "--params", json.dumps({"diarize": False, "language": lang}),
                            "--file", "audio_path=" + a96, "--sync", "--timeout", "300"], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
        cache[name] = r; io.open(cache_p, "w", encoding="utf-8").write(json.dumps(cache, ensure_ascii=False))
    t = cache[name]
    words = [(w, float(s), float(e)) for w, s, e in re.findall(r'"text": *"([^"]+)"[^{}]*?"start": *([0-9.]+)[^{}]*?"end": *([0-9.]+)', t)]
    sp = [(w, s, e) for w, s, e in words if w.strip() and not w.strip().startswith("[")]
    said = "".join(w for w, _, _ in sp)
    ok_text = norm(said) == norm(j["text"])
    if sp:
        st, en = j["s0"] + sp[0][1], j["s0"] + sp[-1][2]
    else:
        st = en = None
    ok_time = bool(sp) and en <= j["must"] and st >= j["t"] - 0.02
    res[name] = {"said": said, "want": j["text"], "ok_text": ok_text, "start": st and round(st, 3), "end": en and round(en, 3),
                 "t": j["t"], "must": j["must"], "ok_time": ok_time, "bg_mean": round(float(np.mean(bg)), 2), "bg_max": round(max(bg), 1),
                 "stretch": round(k, 4), "noise_tags": [w for w, _, _ in words if w.strip().startswith("[")]}
    print(name, "OK" if ok_text and ok_time else "--", res[name]["said"], res[name]["start"], res[name]["end"], "must", j["must"], "bg", res[name]["bg_mean"], res[name]["noise_tags"])
io.open(os.path.join(WD, "select.json"), "w", encoding="utf-8").write(json.dumps(res, indent=1, ensure_ascii=False))
