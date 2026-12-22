# -*- coding: utf-8 -*-
"""X3 互动视频（QTE 一条成片）中文 → 外语嘴型成片，一条命令链。SOP：KB\\方法论\\X3互动视频_多语嘴型SOP.md
2026-11-16 星璃104404/艾琳娜104703 四语定稿后由案子脚本（多语嘴型_20261116\\seedance_*.py）通用化而来。

每句台词：原片取 4s 段（96 帧）作参考视频 + 外语参考配音（豆包克隆，只借音色语气）作参考音频
→ seadance25 视频编辑（只改嘴和声音）→ 体检（对齐/ASR 词对/开口与说完时刻）→ 挑条
→ 人声截取 -16 LUFS → 游戏 json lines[].langT → 补帧(89→96)+整帧贴回原片 → 审听 plan。

用法（cfg = 配置 json，见文末 CONFIG 例）：
  python x3_qte_lipsync.py cfg.json plan              # 只打印每句的段/允许开口/必须说完（先核这个）
  python x3_qte_lipsync.py cfg.json submit [a,b]      # 切段+参考音频+提交（每句每语种 N 条）
  python x3_qte_lipsync.py cfg.json fetch             # 收片（可重复跑）
  python x3_qte_lipsync.py cfg.json select            # 体检 → work/select.json + 自动挑条 picks.json（cfg.picks 优先）
  python x3_qte_lipsync.py cfg.json voice|json|video  # 出游戏资源（json 直接改 cfg 里的 timeline）
  python x3_qte_lipsync.py cfg.json plans             # 审听 plan → 喂 x3_onepiece_build.py
☠单进程跑，别并发（逐帧比对/补帧都按流式写的，但两条 ffmpeg+python 并发在 16G 机器上被系统杀过）。
"""
import json, os, subprocess, sys, io, re, copy, csv, urllib.request, ssl, unicodedata
import numpy as np, cv2

TOOLS = os.path.dirname(os.path.abspath(__file__))
CALL = os.path.expanduser("~/.claude/skills/grfal-api/scripts/call_grfal.py")
FPS, SEGF = 24, 96
LN = {"en": "英语", "ru": "俄语", "de": "德语", "fr": "法语", "es": "西班牙语", "pt": "葡萄牙语", "it": "意大利语", "tr": "土耳其语",
      "pl": "波兰语", "id": "印尼语", "ja": "日语", "ko": "韩语", "uk": "乌克兰语", "th": "泰语", "tw": "繁体中文"}

cfg_path, step = sys.argv[1], sys.argv[2]
C = json.load(io.open(cfg_path, encoding="utf-8"))
WD = C["work"]; os.makedirs(WD, exist_ok=True)
LANGS = C.get("langs", ["en", "ru", "de", "fr"])
jp = os.path.join(WD, "jobs.json")
jobs = json.load(io.open(jp, encoding="utf-8")) if os.path.exists(jp) else {}
save_jobs = lambda: io.open(jp, "w", encoding="utf-8").write(json.dumps(jobs, indent=1, ensure_ascii=False))
run = lambda *a: subprocess.run(list(a), check=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
snap = lambda t: round(t * FPS) / FPS


def text_rows():
    rows = {}
    with io.open(C["text_tsv"], encoding="utf-8", newline="") as f:
        rd = csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        head = next(rd)
        for r in rd:
            if r and r[0].startswith("TXT_HeroClubQte_"):
                rows[r[0]] = dict(zip(head, r))
    return rows


def char_lines(ch):
    """每句：段起点 s0 / 允许开口 allow / 必须说完 must / 中文 (t,dur)。
    规则（11-16 实测）：Seedance 不听「第 X 秒开口」，总在段内 1.5~2.9s 才开口 ⇒ 段要尽量贴「必须说完」往前取 4s，
    同时盖住中文原开口（接回时要把中文嘴型一起盖掉）；开口不得早于上一个 QTE 停点（定格帧保持原片）。"""
    c = C["chars"][ch]
    tl = json.load(io.open(c["timeline"], encoding="utf-8"))
    stops = sorted(q["stop"] for q in tl.get("qte", []))
    out = []
    for i, ln in enumerate(tl["lines"]):
        o = c.get("lines", {}).get(str(i + 1), {})
        t, dur = ln["t"], ln.get("dur", 2.0)
        prev = max([s for s in stops if s <= t] or [-1.0])
        nxt = min([s for s in stops if s > t] or [tl.get("duration", 1e9)])
        must = o.get("must", nxt - 0.02)
        s0 = o.get("s0", snap(max(0.0, min(t - 0.3, must - 4.0))))
        must = min(must, s0 + 3.95)
        allow = o.get("allow", max(prev + 0.05, s0 + 0.1))
        out.append(dict(n=i + 1, s0=s0, allow=allow, must=must, cn_t=t, cn_dur=dur, prev=prev, nxt=nxt, key=ln.get("text")))
    return c, tl, stops, out


def seg_path(ch, L):
    return os.path.join(WD, f"{ch}_seg{L['n']:02d}_{L['s0']:.3f}.mp4")


def step_plan():
    for ch in C["chars"]:
        c, tl, stops, ls = char_lines(ch)
        print(ch, "stops", stops)
        for L in ls:
            print(f"  L{L['n']}: seg [{L['s0']:.3f},{L['s0'] + 4:.3f}]  allow≥{L['allow']:.3f}  must≤{L['must']:.3f}  中文 {L['cn_t']}+{L['cn_dur']}  "
                  f"可说 {L['must'] - L['allow']:.2f}s")


def step_submit(draws):
    rows = text_rows()
    for ch in C["chars"]:
        c, tl, stops, ls = char_lines(ch)
        for L in ls:
            seg = seg_path(ch, L)
            if not os.path.exists(seg):
                run("ffmpeg", "-v", "error", "-y", "-ss", f"{L['s0']:.4f}", "-i", c["base_video"], "-frames:v", str(SEGF),
                    "-an", "-c:v", "libx264", "-crf", "12", "-r", str(FPS), "-pix_fmt", "yuv420p", seg)
            for lang in LANGS:
                txt = c.get("text_override", {}).get(f"{lang}_{L['n']}") or rows[L["key"]][lang]
                txt = txt.strip().strip(".…").strip()
                aud = os.path.join(WD, f"{ch}_{lang}_{L['n']:02d}_ref.wav")
                if not os.path.exists(aud):  # 参考配音前垫到「允许开口」处，只借音色语气（Seedance 不按它的时间说）
                    lead = max(0.0, L["allow"] - L["s0"])
                    run("ffmpeg", "-v", "error", "-y", "-i", c["ref_voice"].format(lang=lang, n=L["n"]), "-af",
                        f"adelay={int(lead * 1000)},apad=whole_dur=4", "-t", "4", "-ar", "48000", "-ac", "1", aud)
                prompt = C.get("prompt_tpl",
                               "保持@Video 1 的画面、人物、动作、镜头运动、光影和画风完全不变（游戏动画角色，厚涂插画风），只修改她的嘴型和声音："
                               "整段只说一句话：在她脸正对镜头时，用{langname}以@Audio 1 的音色和语气轻声说「{text}」，语速自然紧凑，"
                               "最晚在第 {must_rel:.1f} 秒前说完；其余时间嘴唇自然闭合、不说话、不出声。不要背景音乐，不要字幕，不要改变脸型和妆容。"
                               ).format(langname=LN.get(lang, lang), text=txt, must_rel=L["must"] - L["s0"] - 0.2)
                for d in draws:
                    name = f"{ch}_{lang}_{L['n']:02d}_{d}"
                    if name in jobs and jobs[name].get("task"):
                        continue
                    prm = {"prompt": prompt, "model": "seadance25", "ref_types": "参考视频,参考音频", "duration": 4, "resolution": "720p",
                           "aspect_ratio": C.get("aspect", "9:16"), "skip_prompt_enhance": True}
                    r = subprocess.run([sys.executable, CALL, "--tool", "generate_video", "--params", json.dumps(prm, ensure_ascii=False),
                                        "--file", "reference_images=" + seg, "--file", "reference_images=" + aud, "--submit-only"],
                                       capture_output=True, text=True, encoding="utf-8", errors="replace")
                    m = re.search(r"generate_video_[0-9a-f]+_\d+", r.stdout + r.stderr)
                    jobs[name] = {"task": m.group(0) if m else None, "s0": L["s0"], "t": L["allow"], "t_cn": L["cn_t"], "must": L["must"],
                                  "text": txt, "seg": seg}
                    save_jobs()
                    print("submit", name, jobs[name]["task"] or (r.stdout + r.stderr)[-200:])


def step_fetch():
    for name, j in sorted(jobs.items()):
        out = os.path.join(WD, name + ".mp4")
        if os.path.exists(out) or not j.get("task"):
            continue
        r = subprocess.run([sys.executable, CALL, "--check-task", j["task"]], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
        u = re.findall(r"https://[^\s\"]+\.mp4", r)
        if u:
            data = urllib.request.urlopen(urllib.request.Request(u[0], headers={"User-Agent": "x"}), context=ssl.create_default_context()).read()
            open(out, "wb").write(data); print("ok", name)
        else:
            st = re.search(r'"status"\s*:\s*"(\w+)"', r); print("..", name, st.group(1) if st else r[-150:].replace("\n", " "))
            # ☠「无法读取参考视频时长」偶发：删掉 jobs 里这条的 task 再 submit 即可


def nb_frames(p):
    return int(run("ffprobe", "-v", "error", "-select_streams", "v", "-count_frames", "-show_entries", "stream=nb_read_frames",
                   "-of", "csv=p=0", p).stdout.strip())


def step_select():
    cache_p = os.path.join(WD, "asr_cache.json")
    cache = json.load(io.open(cache_p, encoding="utf-8")) if os.path.exists(cache_p) else {}
    norm = lambda s: re.sub(r"[^\w]", "", unicodedata.normalize("NFKD", s.lower().replace("ё", "е"))).replace("\u0301", "")
    must_ovr = {(ch, int(n)): o["must"] for ch, c in C["chars"].items() for n, o in c.get("lines", {}).items() if "must" in o}
    res = {}
    for name, j in sorted(jobs.items()):
        src = os.path.join(WD, name + ".mp4")
        if not os.path.exists(src):
            continue
        ch, lang, n, d = name.rsplit("_", 3)
        nb = nb_frames(src); k = SEGF / nb
        v96, a96 = os.path.join(WD, name + "_96.mp4"), os.path.join(WD, name + "_96.wav")
        if not os.path.exists(a96):  # _96.mp4 = 复制帧拉伸，只给体检用；成片走 x3_seedance_retime
            run("ffmpeg", "-v", "error", "-y", "-i", src, "-filter:v", f"setpts=PTS*{k:.6f},fps={FPS}", "-frames:v", str(SEGF), "-an",
                "-c:v", "libx264", "-crf", "12", v96)
            run("ffmpeg", "-v", "error", "-y", "-i", src, "-vn", "-af", f"atempo={1 / k:.6f}", "-ar", "48000", "-ac", "1", a96)
        ca, cb = cv2.VideoCapture(j["seg"]), cv2.VideoCapture(v96); bg = []; m = None  # ☠必须跟 job 自己的 seg 比
        while True:
            oa, fa = ca.read(); ob, fb = cb.read()
            if not (oa and ob):
                break
            if m is None:
                h, w = fa.shape[:2]; m = np.ones((h, w), bool); m[int(h * .12):int(h * .47), int(w * .14):int(w * .83)] = False  # 去掉脸部
            bg.append(float(cv2.absdiff(fa, fb).mean(2)[m].mean()))
        ca.release(); cb.release()
        if name not in cache:
            r = subprocess.run([sys.executable, CALL, "--tool", "transcribe_audio", "--params", json.dumps({"diarize": False, "language": lang}),
                                "--file", "audio_path=" + a96, "--sync", "--timeout", "300"], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
            cache[name] = r; io.open(cache_p, "w", encoding="utf-8").write(json.dumps(cache, ensure_ascii=False))
        words = [(w, float(s), float(e)) for w, s, e in re.findall(r'"text": *"([^"]+)"[^{}]*?"start": *([0-9.]+)[^{}]*?"end": *([0-9.]+)', cache[name])]
        sp = [(w, s, e) for w, s, e in words if w.strip() and not w.strip().startswith("[")]
        said = "".join(w for w, _, _ in sp)
        st, en = (j["s0"] + sp[0][1], j["s0"] + sp[-1][2]) if sp else (None, None)
        must = must_ovr.get((ch, int(n)), j["must"])
        ok = norm(said) == norm(j["text"]) and bool(sp) and en <= must and st >= j["t"] - 0.02 and np.mean(bg) < 6
        res[name] = {"said": said, "want": j["text"], "ok": ok, "start": st and round(st, 3), "end": en and round(en, 3), "allow": j["t"],
                     "must": must, "bg_mean": round(float(np.mean(bg)), 2), "frames": nb}
        print(name, "OK" if ok else "--", said, res[name]["start"], res[name]["end"], "must", must, "bg", res[name]["bg_mean"])
    io.open(os.path.join(WD, "select.json"), "w", encoding="utf-8").write(json.dumps(res, indent=1, ensure_ascii=False))
    picks = {}
    for name, r in res.items():
        if not r["ok"]:
            continue
        ch, lang, n, d = name.rsplit("_", 3)
        cur = picks.setdefault(ch, {}).setdefault(lang, {}).get(n)
        if cur is None or (r["bg_mean"], r["end"]) < (res[f"{ch}_{lang}_{n}_{cur}"]["bg_mean"], res[f"{ch}_{lang}_{n}_{cur}"]["end"]):
            picks[ch][lang][n] = d
    io.open(os.path.join(WD, "picks.json"), "w", encoding="utf-8").write(json.dumps(picks, indent=1, ensure_ascii=False))
    for ch in C["chars"]:
        _, _, _, ls = char_lines(ch)
        for lang in LANGS:
            miss = [L["n"] for L in ls if f"{L['n']:02d}" not in picks.get(ch, {}).get(lang, {})]
            if miss:
                print("☠无合格条", ch, lang, "句", miss, "→ 加抽（submit c,d）或改 cfg.lines 的 s0/must 后重切段")


def picked(ch, langs):
    auto = json.load(io.open(os.path.join(WD, "picks.json"), encoding="utf-8")) if os.path.exists(os.path.join(WD, "picks.json")) else {}
    sel = json.load(io.open(os.path.join(WD, "select.json"), encoding="utf-8"))
    _, _, _, ls = char_lines(ch)
    for lang in langs:
        for L in ls:
            d = C["chars"][ch].get("picks", {}).get(lang, {}).get(str(L["n"])) or auto[ch][lang][f"{L['n']:02d}"]
            name = f"{ch}_{lang}_{L['n']:02d}_{d}"
            yield lang, L, name, jobs[name], sel[name]


def bounds(name, j, r):
    """截取区间（段内秒）。ASR 词起点常晚 20~100ms（首辅音被切）⇒ 按能量往回找真起点（峰值-28dB；-38 会走进 Seedance ~-40dB 底噪）。"""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(WD, name + "_96.wav"), "-f", "f32le", "-ac", "1", "-ar", "48000", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    db = 20 * np.log10(np.sqrt(np.convolve(x * x, np.ones(480) / 480, "same")[::480]) + 1e-9)
    thr = db.max() - 28
    k = int((r["start"] - j["s0"]) * 100); lo = max(0, k - 35, int((r["allow"] - j["s0"]) * 100))
    while k > lo and db[k - 1] > thr:
        k -= 1
    e0 = int((r["end"] - j["s0"]) * 100); e = e0
    while e < len(db) - 1 and e < e0 + 15 and db[e + 1] > thr:
        e += 1
    return max(lo / 100, k / 100 - 0.03, 0), e / 100 + 0.1


def step_voice():
    for ch, c in C["chars"].items():
        for lang, L, name, j, r in picked(ch, LANGS):
            a0, a1 = bounds(name, j, r)
            dst = os.path.join(WD, "build", "voice", c["skin"], lang, f"line_{L['n']:02d}.ogg")
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            tmp = dst[:-4] + "_raw.wav"
            run("ffmpeg", "-v", "error", "-y", "-ss", f"{a0:.3f}", "-to", f"{a1:.3f}", "-i", os.path.join(WD, name + "_96.wav"),
                "-af", "afade=t=in:d=0.02,areverse,afade=t=in:d=0.08,areverse", tmp)
            m = run("ffmpeg", "-hide_banner", "-i", tmp, "-af", "ebur128", "-f", "null", "-").stderr
            lufs = float(re.findall(r"I:\s+(-?[0-9.]+) LUFS", m)[-1])
            run("ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", f"volume={-16 - lufs:.2f}dB,alimiter=limit=0.89:level=0",
                "-ar", "48000", "-ac", "1", "-c:a", "libvorbis", "-q:a", "6", dst)
            os.remove(tmp)
            print(name, f"[{j['s0'] + a0:.3f},{j['s0'] + a1:.3f}]", "LUFS", lufs, "->", dst)


def step_json():
    for ch, c in C["chars"].items():
        js = json.load(io.open(c["timeline"], encoding="utf-8"))
        for lang, L, name, j, r in picked(ch, LANGS):
            a0, a1 = bounds(name, j, r)
            ln = js["lines"][L["n"] - 1]
            lt = [x for x in ln.get("langT", []) if x["lang"] != lang]
            lt.append({"lang": lang, "t": round(j["s0"] + a0, 3), "dur": round(a1 - a0, 3)})
            ln["langT"] = sorted(lt, key=lambda x: x["lang"])
        io.open(c["timeline"], "w", encoding="utf-8", newline="\n").write(json.dumps(js, ensure_ascii=False, indent=C.get("json_indent", 1)) + "\n")
        print("json", c["timeline"])


def step_video():
    for ch, c in C["chars"].items():
        _, _, stops, _ = char_lines(ch)
        stem = os.path.splitext(os.path.basename(c["base_video"]))[0]
        for lang in LANGS:
            specs = []
            for _, L, name, j, r in picked(ch, [lang]):
                a0, a1 = bounds(name, j, r)
                st, en = j["s0"] + a0, j["s0"] + a1
                on = max(L["prev"] + 0.04, j["s0"], min(L["cn_t"], st) - 0.12)
                nxt = min([s for s in stops if s > max(L["cn_t"], st)] or [1e9])
                # 定格显示 floor(stop*24) 那帧 ⇒ 窗口在那帧开始前关上
                off = min(j["s0"] + 4.0, max(L["cn_t"] + L["cn_dur"], en) + 0.3, int(nxt * FPS) / FPS - 0.01)
                rt = os.path.join(WD, name + "_96r.mp4")
                if not os.path.exists(rt):
                    run(sys.executable, os.path.join(TOOLS, "x3_seedance_retime.py"), os.path.join(WD, name + ".mp4"), rt,
                        "--sharpen", str(C.get("sharpen", 0.5)), "--ref", j["seg"])
                specs += ["--patch", f"{j['s0']}|{rt}|0,0,9999,9999|{on:.3f}|{off:.3f}"]
                print(name, "window", round(on, 3), round(off, 3))
            dst = os.path.join(WD, "build", "video", f"{stem}_{lang}.mp4")
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            print(run(sys.executable, os.path.join(TOOLS, "x3_lipsync_patch.py"), c["base_video"], dst, "--full", "--crf", "18", *specs).stdout[-200:])


def step_plans():
    rows = text_rows()
    os.makedirs(os.path.join(WD, "review"), exist_ok=True)
    for ch, c in C["chars"].items():
        stem = os.path.splitext(os.path.basename(c["base_video"]))[0]
        js = json.load(io.open(c["timeline"], encoding="utf-8"))
        for lang in LANGS:
            tpl = c.get("review_plan")
            p = json.load(io.open(tpl.format(lang=lang), encoding="utf-8")) if tpl else {"qte": [], "subs": [], "voice": {"mode": "clips", "lufs": -16}, "out_lufs": -20}
            p = copy.deepcopy(p)
            p["video_parts"] = [{"src": os.path.join(WD, "build", "video", f"{stem}_{lang}.mp4"), "ss": 0, "to": None}]
            clips, subs = [], [s for s in p.get("subs", []) if s.get("player")]
            for i, ln in enumerate(js["lines"]):
                lt = next(x for x in ln["langT"] if x["lang"] == lang)
                clips.append({"wav": os.path.join(WD, "build", "voice", c["skin"], lang, f"line_{i + 1:02d}.ogg"), "at": lt["t"]})
                subs.append({"t0": lt["t"], "t1": round(lt["t"] + lt["dur"], 3), "text": rows[ln["text"]][lang]})
            p["voice"]["clips"] = clips
            p["subs"] = sorted(subs, key=lambda s: s["t0"])
            out = os.path.join(WD, "review", f"plan_{ch}_{lang}.json")
            json.dump(p, io.open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print(f"python {os.path.join(TOOLS, 'x3_onepiece_build.py')} \"{out}\" \"<桌面>\\{ch}_{lang}.mp4\"")


if __name__ == "__main__":
    {"plan": step_plan, "fetch": step_fetch, "select": step_select, "voice": step_voice, "json": step_json, "video": step_video,
     "plans": step_plans, "submit": lambda: step_submit((sys.argv[3] if len(sys.argv) > 3 else "a,b").split(","))}[step]()

# CONFIG 例（星璃 104404，11-16 定稿实参）：
# {
#  "work": "D:/KB_录屏过程稿/<案子>/seedance",
#  "text_tsv": "D:/x3wt/<wt>/gdconfig/tsv/i18n/Text__Text.tsv",
#  "langs": ["en","ru","de","fr"],
#  "chars": {"xingli": {
#     "skin": "104404",
#     "base_video": "D:/x3wt/<wt>/client/Assets/Res/Video/HeroClubVideo/RoleF1044_104404_interact_intimate_qte.mp4",  ← 必须 git lfs pull 过
#     "timeline":   "D:/x3wt/<wt>/client/Assets/Res/Audio/HeroClubQte/104404/RoleF1044_104404_interact_intimate_qte.json",
#     "ref_voice":  "C:/ADHD_agent/KB/<案子>/星璃_104404/声音/台词_豆包克隆/多语言/game_voice/{lang}/line_0{n}.ogg",
#     "lines": {"1": {"must": 3.40}},          ← 星璃 L1：「嗯」sfx 前 0.36s 静音，3.36 才出声
#     "picks": {},                             ← 留空=按 select 自动挑（通过 + 非脸区差最小）
#     "review_plan": "C:/ADHD_agent/KB/<案子>/星璃_104404/一条成片/plan_v1.3j_A2_{lang}.json"   ← 可省，省了审听片无 BGM/QTE 示意
#  }}
# }
