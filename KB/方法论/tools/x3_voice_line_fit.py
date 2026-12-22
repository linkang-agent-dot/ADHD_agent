# -*- coding: utf-8 -*-
"""单句配音「贴时长 + 归一响度」→ 游戏包 ogg。

用法：python x3_voice_line_fit.py <in.wav> <out.ogg> --max 1.65 [--lufs -16] [--gap 0.18] [--lead 0.08] [--tail 0.12] [--maxtempo 1.3]
做什么：
  1) silencedetect(-40dB, ≥0.12s) 找有声段；首尾静音裁到 lead/tail；句中停顿 > gap 的压成 gap（短停顿原样保留）。
  2) 还超 --max 就整体 atempo 加速（保音高），超过 --maxtempo 报 WARN 不硬压。
  3) 两遍测量后线性增益到 --lufs（游戏包人声与中文同口径 -16，审片成片整体另做 -20），真峰 > -1.5 dBTP 再加 limiter。
  4) 出 vorbis 48k 立体声 192k（同中文 line_0x.ogg 规格），打印 JSON：原时长/有声段/压停顿后/变速倍率/成品时长/响度原值→新值。
为什么（2026-11-12 艾琳娜多语配音）：豆包 Seed-Audio 克隆出的外语句常带 1–2s 戏剧性停顿（德/俄/法 L1 整句 5s+），
时间轴 dur 只有 1.45–1.65s；重抽碰运气不如剪停顿 + ≤1.3 倍变速，语气保住、时长可控。
"""
import argparse, json, re, subprocess, sys, tempfile, os

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")

def dur(p):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).stdout.strip())

def spans(p, total):
    log = run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "silencedetect=n=-40dB:d=0.12", "-f", "null", "-"]).stderr
    ss = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", log)]
    se = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", log)]
    sil = list(zip(ss, se + [total] * (len(ss) - len(se))))
    out, cur = [], 0.0
    for a, b in sil:
        if a > cur + 1e-3:
            out.append((cur, a))
        cur = b
    if cur < total - 1e-3:
        out.append((cur, total))
    return [(round(a, 3), round(b, 3)) for a, b in out if b - a > 0.03]

def loud(p):
    log = run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
    i = float(re.findall(r"I:\s+(-?[0-9.]+) LUFS", log)[-1])
    tp = float(re.findall(r"Peak:\s+(-?[0-9.]+) dBFS", log)[-1])
    return i, tp

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("dst")
    ap.add_argument("--max", type=float, required=True)
    ap.add_argument("--lufs", type=float, default=-16)
    ap.add_argument("--gap", type=float, default=0.18)
    ap.add_argument("--lead", type=float, default=0.08)
    ap.add_argument("--tail", type=float, default=0.12)
    ap.add_argument("--maxtempo", type=float, default=1.3)
    a = ap.parse_args()
    tmp = tempfile.mkdtemp(prefix="vfit_")
    T = dur(a.src); sp = spans(a.src, T)
    if not sp:
        sys.exit("no speech found")
    # 拼接：lead 静音 + 各段（段间停顿 min(原停顿, gap)） + tail 静音
    pieces, filt, k = [], [], 0
    for i, (s, e) in enumerate(sp):
        s0 = max(0.0, s - 0.03); e0 = min(T, e + 0.05)     # 段边留一点呼吸，防切掉辅音
        filt.append(f"[0:a]atrim={s0:.3f}:{e0:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={max(0, e0 - s0 - 0.03):.3f}:d=0.03[s{k}]"); pieces.append(f"[s{k}]"); k += 1
        if i < len(sp) - 1:
            g = min(sp[i + 1][0] - e, a.gap)
            filt.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{max(0.0, g - 0.08):.3f}[g{k}]"); pieces.append(f"[g{k}]"); k += 1
    filt.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{a.lead:.3f}[lead]")
    filt.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{a.tail:.3f}[tail]")
    chain = "[lead]" + "".join(pieces) + "[tail]"
    n = len(pieces) + 2
    filt.append(f"{chain}concat=n={n}:v=0:a=1[c]")
    tight = os.path.join(tmp, "tight.wav")
    r = run(["ffmpeg", "-v", "error", "-y", "-i", a.src, "-filter_complex", ";".join(filt).replace("[0:a]", "[0:a]aresample=48000,aformat=channel_layouts=stereo,"), "-map", "[c]", "-ar", "48000", "-ac", "2", tight])
    if r.returncode:
        sys.exit(r.stderr)
    Lt = dur(tight)
    tempo = 1.0 if Lt <= a.max else Lt / a.max
    warn = None
    if tempo > a.maxtempo:
        warn = f"需要 {tempo:.3f} 倍才贴进 {a.max}s，超过上限 {a.maxtempo}，按上限出（成品会超时长）"
        tempo = a.maxtempo
    fit = os.path.join(tmp, "fit.wav")
    af = (f"atempo={tempo:.4f}," if tempo > 1.0001 else "") + "aresample=48000"
    run(["ffmpeg", "-v", "error", "-y", "-i", tight, "-af", af, "-ac", "2", fit])
    i0, tp0 = loud(fit)
    gain = a.lufs - i0
    lim = tp0 + gain > -1.5
    af2 = f"volume={gain:.2f}dB" + (",alimiter=limit=0.84:attack=1:release=30:level=disabled" if lim else "")
    r = run(["ffmpeg", "-v", "error", "-y", "-i", fit, "-af", af2, "-c:a", "libvorbis", "-b:a", "192k", "-ar", "48000", "-ac", "2", a.dst])
    if r.returncode:
        sys.exit(r.stderr)
    i1, tp1 = loud(a.dst)
    src_i, _ = loud(a.src)
    info = {"src": os.path.basename(a.src), "src_dur": round(T, 3), "speech_spans": sp, "tight_dur": round(Lt, 3), "tempo": round(tempo, 3),
            "out_dur": round(dur(a.dst), 3), "max": a.max, "lufs_src": src_i, "lufs_out": i1, "truepeak_out": tp1, "limiter": lim, "warn": warn}
    print(json.dumps(info, ensure_ascii=False))
    import shutil; shutil.rmtree(tmp, ignore_errors=True)

if __name__ == "__main__":
    main()
