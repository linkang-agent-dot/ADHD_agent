# -*- coding: utf-8 -*-
"""Seedance 四语嘴型：按 PICKS 出游戏资源（接 seedance_select.py 之后）。
每句一条 take（已 setpts 拉回 96 帧、与原片逐帧对齐，非脸区差≈3~4）：
 ① 人声 = take 自念（路线A），截 [能量真起点-0.03, 能量尾+0.1]（bounds()），线性增益到 -16 LUFS + alimiter → voice/{lang}/line_0n.ogg
 ② langT = {lang, t=段起+截取起点, dur=截取长} 写进游戏 json（cn 的 t/dur 不动）
 ③ 画面 = seedance_retime.py（89→96 帧只插中间帧+unsharp 0.5）→ x3_lipsync_patch.py --full：窗口 [min(中文开口,外语开口)-0.12, max(中文说完,外语说完)+0.3] ∩ 段内，
    且开窗不早于上一个 QTE 停点+0.04（停点定格帧保持原片）；窗口两头 3 帧渐变。
用法: python seedance_build.py voice|video|json [lang...]
产物: WD/build/{voice,video}/...；json 改的是 worktree 里的游戏 json。
口径（11-16 用户）：只要嘴型和声音对上不穿帮；某句 Seedance 自念不理想可换豆包配音挪进它的张嘴区间（PICKS 里 voice='doubao'）。
"""
import json, os, subprocess, sys, io, re, uuid, shutil
import numpy as np
WD = r"D:\KB_录屏过程稿\产出-本地化与美术\X3\11月至尊层3QTE_20261110\多语嘴型_20261116\seedance"
WT = r"D:\x3wt\xingli-kiss-long-df-20261116\client\Assets"
PATCH = r"C:\ADHD_agent\KB\方法论\tools\x3_lipsync_patch.py"
OUT = os.path.join(WD, "build")
CH = {
    "xingli": dict(skin="104404", hero="1044", stops=[1.4, 9.072, 14.772], cn=[(1.48, 1.47), (8.064, 0.96), (13.934, 0.79)]),
    "elina": dict(skin="104703", hero="1047", stops=[0.333, 9.553, 15.245, 18.353], cn=[(2.3, 1.65), (16.303, 1.45)]),
}
# 11-16 挑条：select 通过 + 非脸区差最小（同分取先说完的）
PICKS = {
    "xingli": {"en": ["c", "c", "c"], "de": ["c", "d", "d"], "fr": ["c", "d", "c"], "ru": ["c", "c", "d"]},
    "elina": {"en": ["a", "d"], "de": ["b", "c"], "fr": ["b", "d"], "ru": ["a", "a"]},
}
# 星璃 L1 原 must=2.98 是按「嗯」sfx t=3.0 定的；实测该 ogg 前 0.36s 静音，3.36 才出声 ⇒ 放宽到 3.40（俄语 3.36 说完，尾音贴着「嗯」起声）
MUST = {("xingli", 0): 3.40}
jobs = json.load(io.open(os.path.join(WD, "jobs.json"), encoding="utf-8"))
sel = json.load(io.open(os.path.join(WD, "select.json"), encoding="utf-8"))
run = lambda *a: subprocess.run(list(a), check=True, capture_output=True, text=True, encoding="utf-8", errors="replace")


def lines(ch, langs):
    for lang in langs:
        for i, d in enumerate(PICKS[ch][lang]):
            name = f"{ch}_{lang}_{i + 1:02d}_{d}"
            r, j = sel[name], jobs[name]
            must = MUST.get((ch, i), r["must"])
            assert r["ok_text"] and r["end"] <= must and r["start"] >= r["t"] - 0.02, name
            yield lang, i, name, j, r


def bounds(name, j, r):
    """截取区间（段内秒）。ASR 词起点常晚 20~100ms（首辅音被切）⇒ 从 ASR 起点往回找能量真起点（≤0.35s，不早于允许开口 t）。"""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(WD, name + "_96.wav"), "-f", "f32le", "-ac", "1", "-ar", "48000", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    db = 20 * np.log10(np.sqrt(np.convolve(x * x, np.ones(480) / 480, "same")[::480]) + 1e-9)  # 10ms 一格
    thr = db.max() - 28  # -38 会一路走进底噪（Seedance 人声底噪约峰值下 35~40dB）
    k = int((r["start"] - j["s0"]) * 100)
    lo = max(0, k - 35, int((r["t"] - j["s0"]) * 100))
    while k > lo and db[k - 1] > thr:
        k -= 1
    a0 = max(lo / 100, k / 100 - 0.03, 0)
    e = int((r["end"] - j["s0"]) * 100)
    while e < len(db) - 1 and e < int((r["end"] - j["s0"]) * 100) + 15 and db[e + 1] > thr:
        e += 1
    return a0, e / 100 + 0.1


def voice(ch, langs):
    for lang, i, name, j, r in lines(ch, langs):
        a0, a1 = bounds(name, j, r)
        dst = os.path.join(OUT, "voice", CH[ch]["skin"], lang, f"line_{i + 1:02d}.ogg")
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        tmp = dst[:-4] + "_raw.wav"
        run("ffmpeg", "-v", "error", "-y", "-ss", f"{a0:.3f}", "-to", f"{a1:.3f}", "-i", os.path.join(WD, name + "_96.wav"),
            "-af", "afade=t=in:d=0.02,areverse,afade=t=in:d=0.08,areverse", tmp)
        m = run("ffmpeg", "-hide_banner", "-i", tmp, "-af", "ebur128", "-f", "null", "-").stderr
        lufs = float(re.findall(r"I:\s+(-?[0-9.]+) LUFS", m)[-1])
        run("ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", f"volume={-16 - lufs:.2f}dB,alimiter=limit=0.89:level=0",
            "-ar", "48000", "-ac", "1", "-c:a", "libvorbis", "-q:a", "6", dst)
        os.remove(tmp)
        print(name, "voice", f"[{j['s0']+a0:.3f},{j['s0']+a1:.3f}] asr [{r['start']},{r['end']}]", "LUFS", lufs)


def video(ch, langs):
    c = CH[ch]
    base = os.path.join(WT, "Res", "Video", "HeroClubVideo", f"RoleF{c['hero']}_{c['skin']}_interact_intimate_qte.mp4")
    for lang in langs:
        specs = []
        for _, i, name, j, r in lines(ch, [lang]):
            s0 = j["s0"]; seg_end = s0 + 4.0
            a0, a1 = bounds(name, j, r)
            r = dict(r, start=s0 + a0, end=s0 + a1)  # 窗口跟实际截的人声走（含前置气口）
            cn_t, cn_d = c["cn"][i]
            prev = max([s for s in c["stops"] if s <= min(cn_t, r["start"])] or [-1])
            on = max(prev + 0.04, s0, min(cn_t, r["start"]) - 0.12)
            nxt = min([s for s in c["stops"] if s > max(cn_t, r["start"])] or [1e9])
            # 定格显示的是 floor(stop*24) 那帧 ⇒ 窗口要在那帧开始前关上（v2 星璃 L2 段尾 9.083 > 停点 9.072）
            off = min(seg_end, max(cn_t + cn_d, r["end"]) + 0.3, int(nxt * 24) / 24 - 0.01)
            assert not any(on < s < off for s in c["stops"]), (name, on, off)
            rt = os.path.join(WD, name + "_96r.mp4")  # 只插中间帧不复制帧 + 锐化补 Seedance 偏软（seedance_retime.py）
            if not os.path.exists(rt):
                run(sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "seedance_retime.py"),
                    os.path.join(WD, name + ".mp4"), rt, "--sharpen", "0.5", "--ref", j.get("seg") or os.path.join(WD, f"{ch}_seg{i + 1:02d}_4s.mp4"))
            specs += ["--patch", f"{s0}|{rt}|0,0,720,1280|{on:.3f}|{off:.3f}"]
            print(name, "window", round(on, 3), round(off, 3))
        dst = os.path.join(OUT, "video", f"RoleF{c['hero']}_{c['skin']}_interact_intimate_qte_{lang}.mp4")
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        print(run(sys.executable, PATCH, base, dst, "--full", "--crf", "18", *specs).stdout)


def write_json(ch, langs):
    c = CH[ch]
    p = os.path.join(WT, "Res", "Audio", "HeroClubQte", c["skin"], f"RoleF{c['hero']}_{c['skin']}_interact_intimate_qte.json")
    js = json.load(io.open(p, encoding="utf-8"))
    for lang, i, name, j, r in lines(ch, langs):
        ln = js["lines"][i]
        lt = [x for x in ln.get("langT", []) if x["lang"] != lang]
        a0, a1 = bounds(name, j, r)
        lt.append({"lang": lang, "t": round(j["s0"] + a0, 3), "dur": round(a1 - a0, 3)})
        ln["langT"] = sorted(lt, key=lambda x: x["lang"])
    io.open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(js, ensure_ascii=False, indent=1) + "\n")
    print("json", p)


if __name__ == "__main__":
    step, langs = sys.argv[1], sys.argv[2:] or ["en", "ru", "de", "fr"]
    for ch in CH:
        {"voice": voice, "video": video, "json": write_json}[step](ch, langs)
