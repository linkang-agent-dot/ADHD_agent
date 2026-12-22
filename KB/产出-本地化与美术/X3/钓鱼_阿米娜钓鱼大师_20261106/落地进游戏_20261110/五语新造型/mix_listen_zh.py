# -*- coding: utf-8 -*-
"""阿米娜第2层 中文审听整片混音（全豆包）。

链路（画面）：L01 → 收口(L01) → 接竿 → L02 → 收口(L02) → 引手扶腰R4 → R4→S03 → L03 → 收口(L03) → 743c 收口到等待 → 等待循环×N
声音：对白（各 talk 段自带） + BGM 全程循环（对白段 duck 到 0.35，fade 0.3s） + 等待段首次「成功」时刻叠 react + amb（模拟 QTE 成功）
整体响度 -20 LUFS（loudnorm 两遍取一遍近似即可，交付时各素材另按 3c 口径单独定响度）。

用法：python mix_listen_zh.py <talk版本前缀> <BGM文件> <输出mp4> [等待循环次数=2]
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
K = os.path.abspath(os.path.join(HERE, "..", ".."))
NQ = os.path.join(K, "皮肤互动_QTE_20261106", "主界面同款_尾帧衔接修订_20261110", "视频")
SND = os.path.join(HERE, "声音")
TMP = os.path.join(HERE, "审听_tmp")


def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                capture_output=True, text=True).stdout)


def talk_gain_db(src, target=-20.0):
    """测对白段整体响度，返回统一到 target 所需的固定增益（dB）。
    ☠ 不能用动态 loudnorm 处理短对白段：几秒长的片段会被吞尾（实测 4.2s 只剩 1.3s），整条音轨比画面短 9s、台词全错位。"""
    log = subprocess.run(["ffmpeg", "-v", "info", "-i", src, "-af", "ebur128=peak=none", "-f", "null", "-"],
                         capture_output=True, text=True, errors="replace").stderr
    import re
    m = re.findall(r"I:\s+(-?[0-9.]+) LUFS", log)
    return (target - float(m[-1])) if m else 0.0


REF_COLOR = os.path.join(K, "皮肤互动_QTE_20261106", "主界面同款_尾帧衔接修订_20261110", "首帧与皮肤", "S03_主界面同款_R2_共用锚点.png")


def _frames_small(src):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vf", "scale=180:320", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, 320, 180, 3).astype(np.float64)


def color_lut(src, ref_img=None):
    """本段首帧对「上一段真实末帧」逐通道校色（3c 规则：新生成段都要对上一段末帧校色）。
    ref_img=None（链路第一段）时不校。统计取画面上部 40%（天空+海面），不受手/姿势影响。
    ☠ 2026-11-10 用户：「定格那段突然色调变了」——说话片首帧用了锚点 png（生图色调≠视频帧），
      根治=说话片首帧改用前一段视频真实末帧；本函数只做残差校正。"""
    import numpy as np
    from PIL import Image
    if ref_img is None:
        return "null"
    ref = np.asarray(Image.open(ref_img).convert("RGB").resize((180, 320)), np.float64)[:128]
    fr = _frames_small(src)
    seg = fr[0][:128]
    expr = []
    for ch in range(3):
        mu, sd = seg[..., ch].mean(), seg[..., ch].std() + 1e-6
        mur, sdr = ref[..., ch].mean(), ref[..., ch].std() + 1e-6
        expr.append(f"clip((val-{mu:.3f})*{sdr / sd:.5f}+{mur:.3f}\\,0\\,255)")
    return "lutrgb=r='{}':g='{}':b='{}'".format(*expr)


def static_tail(src, keep=0.2, min_hold=0.4, thr=0.15):
    """返回去掉段尾静止部分后的时长（静止 > min_hold 秒时只留 keep 秒）；不冻结帧凑时长。"""
    import numpy as np
    fr = _frames_small(src).mean(axis=3)
    d = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))
    n = len(d)
    i = n
    while i > 0 and d[i - 1] < thr:
        i -= 1
    hold = (n - i) / 24
    total = len(fr) / 24
    return total - (hold - keep) if hold > min_hold else total


def norm(src, dst, talk, ref_img=None):
    """统一 720×1280/24fps/48k 立体声；非 talk 段补静音。音轨一律 apad+atrim 到画面时长，保证逐段音画等长。
    本段对上一段真实末帧校色；非 talk 段裁掉段尾静止（talk 段的收口要留给口型，不裁）。"""
    vd = dur(src) if talk else min(dur(src), static_tail(src))
    vf = ["-vf", f"scale=720:1280:flags=lanczos,fps=24,{color_lut(src, ref_img)},setpts=PTS-STARTPTS"]
    enc = ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2"]
    fix = f"apad,atrim=0:{vd:.4f},asetpts=PTS-STARTPTS"
    if talk:
        g = talk_gain_db(src)
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", src] + vf + ["-af", f"aresample=48000,volume={g:.2f}dB,{fix}"] + enc + ["-t", f"{vd:.4f}", dst]
    else:
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", src, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"] + vf + \
              ["-map", "0:v", "-map", "1:a", "-af", fix] + enc + ["-t", f"{vd:.4f}", dst]
    subprocess.run(cmd, check=True)


def main():
    ver, bgm, out = sys.argv[1], sys.argv[2], sys.argv[3]
    loops = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    os.makedirs(TMP, exist_ok=True)
    C, B = os.path.join(HERE, "裁剪_zhR2"), os.path.join(HERE, "接段_zhR2")
    chain = [
        (os.path.join(C, f"zh_L01_{ver}.mp4"), True),
        (os.path.join(B, f"zh_L01_{ver}_后_SE_收口.mp4"), False),
        (os.path.join(HERE, "接段_R3", "zh_L01后_SE_接竿.mp4"), False),
        (os.path.join(C, f"zh_L02_{ver}.mp4"), True),
        (os.path.join(B, f"zh_L02_{ver}_后_SE_收口.mp4"), False),
        (os.path.join(HERE, "接段_R4_引手扶腰F", "zh_引手扶腰R4_F.mp4"), False),
        (os.path.join(HERE, "接段_R4_引手扶腰F", "zh_引手扶腰R4后_SE_收到S03_C.mp4"), False),
        (os.path.join(C, f"zh_L03_{ver}.mp4"), True),
        (os.path.join(B, f"zh_L03_{ver}_后_SE_收口.mp4"), False),
        (os.path.join(NQ, "说话收口_到QTE实际首帧_SE接段.mp4"), False),
    ] + [(os.path.join(NQ, "QTE1_主界面同款_SS等待.mp4"), False)] * loops
    parts, t, talk_spans, wait_start, prev_last = [], 0.0, [], None, None
    for i, (src, talk) in enumerate(chain):
        if not os.path.exists(src):
            raise SystemExit(f"缺: {src}")
        dst = os.path.join(TMP, f"{ver}_{i:02d}.mov")
        norm(src, dst, talk, prev_last)
        prev_last = os.path.join(TMP, f"{ver}_{i:02d}_last.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.06", "-i", dst, "-frames:v", "1", "-update", "1", prev_last], check=True)
        d = dur(dst)
        if talk:
            talk_spans.append((t, t + d))
        if "SS等待" in src and wait_start is None:
            wait_start = t
        parts.append(dst)
        t += d
    total = t
    lst = os.path.join(TMP, f"{ver}_list.txt")
    open(lst, "w", encoding="utf-8").write("".join(f"file '{p}'\n" for p in parts))
    base = os.path.join(TMP, f"{ver}_base.mov")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-crf", "18", "-r", "24", "-c:a", "pcm_s16le", base], check=True)
    # BGM 音量包络：对白段轻压到 0.7（≈-3dB，用户 11-10「可以压低一点点」；原 0.35≈-9dB 太多），边界 0.3s 线性过渡
    DUCK = 0.7
    expr = "1"
    for a, b in talk_spans:
        expr = (f"if(between(t,{a-0.3:.3f},{b+0.3:.3f}),"
                f"max({DUCK},1-{1-DUCK:.2f}*min(min(1,(t-({a-0.3:.3f}))/0.3),min(1,({b+0.3:.3f}-t)/0.3))),{expr})")
    succ = (wait_start or total - 3) + 2.0          # 等待开始 2 秒后模拟一次 QTE 成功
    react = os.path.join(SND, "heroclub_qte_react_amina_softlaugh_doubao_a.mp3")
    amb = os.path.join(SND, "heroclub_qte_amb_amina_boat_cloth_doubao_src.mp3")
    fc = (f"[1:a]aloop=loop=-1:size=2e9,atrim=0:{total:.3f},asetpts=PTS-STARTPTS,volume='{expr}':eval=frame,"
          f"volume=0.22,afade=t=in:d=0.8,afade=t=out:st={max(0,total-1.0):.3f}:d=1.0[bgm];"
          f"[2:a]adelay={int(succ*1000)}|{int(succ*1000)},volume=1.0[rx];"
          f"[3:a]adelay={int(succ*1000)}|{int(succ*1000)},volume=2.2[amb];"
          f"[0:a][bgm][rx][amb]amix=inputs=4:duration=first:normalize=0[a]")
    premix = os.path.join(TMP, f"{ver}_premix.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", base, "-i", bgm, "-i", react, "-i", amb, "-filter_complex", fc,
                    "-map", "[a]", "-c:a", "pcm_s16le", "-ar", "48000", premix], check=True)
    # 两遍 loudnorm：先测，再按实测值线性归一到 -20 LUFS / TP -1.5（单遍实测会低 1~2 LU）
    log = subprocess.run(["ffmpeg", "-v", "info", "-i", premix, "-af", "loudnorm=I=-20:TP=-1.5:LRA=11:print_format=json",
                          "-f", "null", "-"], capture_output=True, text=True, errors="replace").stderr
    m = json.loads(log[log.rindex("{"):log.rindex("}") + 1])
    ln2 = (f"loudnorm=I=-20:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
           f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", base, "-i", premix, "-filter_complex", f"[1:a]{ln2},aresample=48000[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", out], check=True)
    meta = {"version": ver, "bgm": os.path.basename(bgm), "total": round(total, 3), "talk_spans": talk_spans,
            "qte_success_at": round(succ, 3)}
    json.dump(meta, open(out + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(meta, ensure_ascii=False))


if __name__ == "__main__":
    main()
