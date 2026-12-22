# -*- coding: utf-8 -*-
"""R6 v3 中文审片：快剪版（用户 11-11 看参考 p11 后选「复用画面快剪」）+ 对话字幕 UI + 玩家文字回应。
相对 v2：开场 A1 只留末 2.5s；删 T2「过来呀，帮我握着，别松手」整句（A2 后直接 QTE1）；动作段提速；等待段只放 2.5s；
T1 换豆包克隆重配（N1v3_h「偷看多久啦？嗯？」）；字幕照 p11 样式（金色小名字+细线、白字居中、无底框）；玩家句只显示文字不配音。
用法：python build_r6_v3.py <输出mp4>
复用 build_r6_zh.py 的 norm / luma_bridge / overlay_png（QTE 示意）。
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_r6_zh as Z  # noqa: E402
from mix_listen_zh import dur  # noqa: E402  (build_r6_zh 已把 五语新造型 加进 sys.path)

Z.QTE["W1"] = ("Q1", "hold", (0.70, 0.76), "长按 · 扶住她的腰")   # v3 新 W1 构图：腰侧在画面右下
SEG, TMP = Z.SEG, os.path.join(HERE, "总装v3_tmp")
FONT_B, FONT_R = r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\msyh.ttc"
# 段名: (起点秒, 终点秒或None, 速度)；源文件默认 段\<名>.mp4
OPS = [("A1", 0.8, None, 1.7), ("T1", 0, None, 1.0), ("A2", 0, None, 1.5), ("W1", 0, 2.5, 1.0),
       ("A3", 0, None, 1.5), ("T3", 0, None, 1.0), ("A4", 0, None, 1.4), ("T4", 0, None, 1.0), ("W2", 0, 2.5, 1.0),
       ("A5", 0, None, 1.4), ("T5", 0, None, 1.0), ("W3", 0, 2.5, 1.0), ("A6", 0, None, 1.2), ("T6R", 0, None, 1.0)]
SRC = {"T6R": "T6_raw.mp4", "A1": "A1v31.mp4"}   # v3.1：开场换 kling 首尾帧重出（首=主体段画风背影帧，尾=T1 首帧）            # 末段用原片全长（台词后自然闭嘴收尾，给玩家「好。」留时间）
DISSOLVE = {"A3", "A4"}                # A3：W1 已按新 T1/A2 重出，与旧 A3 首帧不连续，放在 QTE1 成功节拍上溶解；A4：画风回正交界
NAME = "阿米娜"
LINES = {"T1": "偷看多久啦？嗯？", "T3": "手这么烫……是在想我吧？", "T4": "鱼不钓了。现在，只想钓你。",
         "T5": "胆子变大了嘛……那，再靠近一点。", "T6R": "嗯……再待一会儿，好不好？"}
# 玩家句：(挂在哪段, 段内起点, 时长, 文字)
PLAYER = [("A2", 0.15, 1.9, "从你坐下就在看了。"), ("A4", 0.15, 1.9, "……被你发现了。"), ("T6R", -1.05, 1.0, "好。")]


def prep(name, a, b, speed):
    src = os.path.join(SEG, SRC.get(name, name + ".mp4"))
    dst = os.path.join(TMP, f"src_{name}.mp4")
    talk = name.startswith("T")
    vf = f"trim=start={a}" + (f":end={b}" if b else "") + f",setpts=(PTS-STARTPTS)/{speed}"
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", f"[0:v]{vf}[v]", "-map", "[v]"]
    if talk:
        cmd += ["-map", "0:a", "-af", f"atrim=start={a}" + (f":end={b}" if b else "") + ",asetpts=PTS-STARTPTS", "-c:a", "aac"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-r", "24", dst]
    subprocess.run(cmd, check=True)
    return dst, talk


def sub_png(text, out, speaker=None):
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    W, H = 720, 1280
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ft = ImageFont.truetype(FONT_R, 30)
    tw = d.textlength(text, font=ft)
    ty = int(H * 0.655)
    col = (255, 255, 255, 255) if speaker else (214, 226, 240, 255)
    if speaker:   # p11：名字在台词左上方，金色小字 + 下方细线
        fn = ImageFont.truetype(FONT_B, 24)
        nx = max(40, int(W / 2 - max(tw, 260) / 2) - 20)
        d.text((nx, ty - 46), speaker, font=fn, fill=(232, 199, 122, 255))
        d.line([(nx, ty - 12), (nx + 240, ty - 12)], fill=(232, 199, 122, 170), width=2)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text(((W - tw) / 2 + 1, ty + 2), text, font=ft, fill=(0, 0, 0, 200))
    sh = sh.filter(ImageFilter.GaussianBlur(3))
    im = Image.alpha_composite(sh, im)
    ImageDraw.Draw(im).text(((W - tw) / 2, ty), text, font=ft, fill=col)
    im.save(out)


def grade_lock(src, dst, ref_t, alpha=0.85, beta=0.5, cuts=()):
    """整片逐帧调色锁定到参考段（11-11 用户：「阿米娜还是也有色调的问题」）。
    逐段对上一段末帧校色只保证接缝连续，挡不住段内持续漂暖（实测 Lab b 从 T1 的 7 爬到 A6 的 22）。
    做法：参考帧=ref_t 秒（T1 中段）。每帧算 RGB 均值 → 色比 R/G、B/G 往参考拉 alpha（白平衡/色相）；
    亮度往参考拉 beta 且只提不压（g_y≥1）；增益按 0.5s 滑动平均防闪，再整片套用。保留音轨。"""
    import numpy as np
    W, H = 720, 1280
    small = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vf", "scale=90:160", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           capture_output=True).stdout
    fr = np.frombuffer(small, np.uint8).reshape(-1, 160, 90, 3).astype(np.float64)
    m = fr.mean(axis=(1, 2))                                   # 每帧 RGB 均值
    ref = m[int(round(ref_t * 24))]
    y = m @ np.array([0.299, 0.587, 0.114]); yref = ref @ np.array([0.299, 0.587, 0.114])
    gy = np.clip((yref / y) ** beta, 1.0, 1.12)
    gr = np.clip(((ref[0] / ref[1]) / (m[:, 0] / m[:, 1])) ** alpha, 0.85, 1.15)
    gb = np.clip(((ref[2] / ref[1]) / (m[:, 2] / m[:, 1])) ** alpha, 0.85, 1.3)
    k = np.ones(12) / 12
    sm1 = lambda v: np.convolve(np.pad(v, 6, mode="edge"), k, mode="same")[6:-6]
    bounds = [0] + [int(round(c * 24)) for c in cuts if 0 < c * 24 < len(m)] + [len(m)]
    def sm(v):   # ☠只在段内平滑：跨接缝平滑会把两侧增益混在一起，接缝色差反而修不下去
        o = np.empty_like(v)
        for a, b in zip(bounds[:-1], bounds[1:]):
            o[a:b] = sm1(v[a:b]) if b - a > 12 else v[a:b].mean()
        return o
    G = np.stack([sm(gy * gr), sm(gy), sm(gy * gb)], 1)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    w = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
                          "-i", src, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-c:a", "copy", dst],
                         stdin=subprocess.PIPE)
    i = 0
    while True:
        buf = p.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        g = G[min(i, len(G) - 1)]
        f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32) * g.astype(np.float32)
        w.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes()); i += 1
    w.stdin.close(); p.wait(); w.wait()
    return {"ref_t": ref_t, "gain_R": [round(float(G[:, 0].min()), 3), round(float(G[:, 0].max()), 3)],
            "gain_B": [round(float(G[:, 2].min()), 3), round(float(G[:, 2].max()), 3)], "gain_Y_max": round(float(G[:, 1].max()), 3)}


def main():
    out = sys.argv[1]
    os.makedirs(TMP, exist_ok=True)
    parts, t, talk_spans, qte_marks, prev_last, starts, durs = [], 0.0, [], [], None, {}, {}
    for i, (name, a, b, sp) in enumerate(OPS):
        src, talk = prep(name, a, b, sp)
        dst = os.path.join(TMP, f"{i:02d}_{name}.mov")
        Z.norm(src, dst, talk, prev_last)
        if prev_last:
            raw = os.path.join(TMP, f"{i:02d}_{name}_pre.mov"); os.replace(dst, raw)
            Z.luma_bridge(raw, dst, prev_last, static=not name.startswith("A"))
            if name in DISSOLVE:
                raw2 = os.path.join(TMP, f"{i:02d}_{name}_prex.mov"); os.replace(dst, raw2)
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw2, "-loop", "1", "-t", "0.5", "-i", prev_last, "-filter_complex",
                                "[1:v]scale=720:1280,format=rgba,fade=t=out:st=0:d=0.3:alpha=1[o];[0:v][o]overlay=0:0:eof_action=pass[v]",
                                "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "copy", dst], check=True)
        clean = dst
        if name in Z.QTE:
            ov = os.path.join(TMP, f"{name}_qte.png"); Z.overlay_png(name, ov)
            dst2 = os.path.join(TMP, f"{i:02d}_{name}_qte.mov")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", dst, "-loop", "1", "-i", ov, "-filter_complex",
                            "[1:v]format=rgba,fade=t=in:st=0.3:d=0.3:alpha=1[o];[0:v][o]overlay=0:0:shortest=1[v]",
                            "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "copy", dst2], check=True)
            dst = dst2
        prev_last = os.path.join(TMP, f"{i:02d}_{name}_last.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.06", "-i", clean, "-frames:v", "1", "-update", "1", prev_last], check=True)
        d = dur(dst); starts[name], durs[name] = t, d
        if talk:
            talk_spans.append((round(t, 3), round(t + d, 3)))
        if name in Z.QTE:
            qte_marks.append((Z.QTE[name][0], round(t + d - 0.15, 3)))
        parts.append(dst); t += d
    total = t
    lst = os.path.join(TMP, "list.txt")
    open(lst, "w", encoding="utf-8").write("".join(f"file '{p}'\n" for p in parts))
    base = os.path.join(TMP, "base.mov")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-crf", "18", "-r", "24", "-c:a", "pcm_s16le", base], check=True)
    if os.environ.get("GRADE_LOCK", "1") == "1":
        graded = os.path.join(TMP, "base_graded.mov")
        ref_t = starts["T1"] + durs["T1"] / 2
        gl = grade_lock(base, graded, ref_t, cuts=[v for v in starts.values() if v > 0])
        print("grade_lock", gl)
        base = graded
    # 字幕层（UI 侧示意；正式由客户端字幕组件出，文字进 Text 表）
    subs = []
    for name, text in LINES.items():
        s = starts[name] + 0.15
        e = starts[name] + (durs[name] - (1.15 if name == "T6R" else 0.1))
        subs.append((round(s, 2), round(e, 2), NAME, text))
    for seg, off, ln, text in PLAYER:
        s = starts[seg] + (off if off >= 0 else durs[seg] + off)
        subs.append((round(s, 2), round(s + ln, 2), None, text))
    subs.sort()
    inputs, fc, last = ["-i", base], [], "[0:v]"
    for k, (s, e, spk, text) in enumerate(subs):
        p = os.path.join(TMP, f"sub_{k:02d}.png"); sub_png(text, p, spk)
        inputs += ["-loop", "1", "-t", f"{total:.2f}", "-i", p]
        fc.append(f"{last}[{k+1}:v]overlay=0:0:enable='between(t,{s},{e})'[v{k}]"); last = f"[v{k}]"
    subbed = os.path.join(TMP, "subbed.mov")
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", ";".join(fc), "-map", last, "-map", "0:a",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "copy", "-t", f"{total:.3f}", subbed], check=True)
    # 声音：同 v2（BGM 全程说话压 0.7 + QTE 成功反应声/环境声 + 两遍 loudnorm）
    DUCK, expr = 0.7, "1"
    for a, b in talk_spans:
        expr = (f"if(between(t,{a-0.3:.3f},{b+0.3:.3f}),"
                f"max({DUCK},1-{1-DUCK:.2f}*min(min(1,(t-({a-0.3:.3f}))/0.3),min(1,({b+0.3:.3f}-t)/0.3))),{expr})")
    ins = ["-i", subbed, "-i", Z.BGM]
    afc = [f"[1:a]aloop=loop=-1:size=2e9,atrim=0:{total:.3f},asetpts=PTS-STARTPTS,volume='{expr}':eval=frame,"
           f"volume=0.22,afade=t=in:d=0.8,afade=t=out:st={max(0, total-1.2):.3f}:d=1.2[bgm]"]
    labels, k = ["[0:a]", "[bgm]"], 2
    for q, at in qte_marks:
        f, vol = Z.REACT[q]; ms = int(at * 1000)
        ins += ["-i", f, "-i", Z.AMB]
        afc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms},volume={vol}[r{k}]")
        afc.append(f"[{k+1}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:2.5,afade=t=out:st=1.8:d=0.7,adelay={ms}|{ms},volume=2.0[m{k}]")
        labels += [f"[r{k}]", f"[m{k}]"]; k += 2
    afc.append("".join(labels) + f"amix=inputs={len(labels)}:duration=first:normalize=0[a]")
    premix = os.path.join(TMP, "premix.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + ins + ["-filter_complex", ";".join(afc), "-map", "[a]", "-c:a", "pcm_s16le", "-ar", "48000", premix], check=True)
    log = subprocess.run(["ffmpeg", "-v", "info", "-i", premix, "-af", "loudnorm=I=-20:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                         capture_output=True, text=True, errors="replace").stderr
    m = json.loads(log[log.rindex("{"):log.rindex("}") + 1])
    ln2 = (f"loudnorm=I=-20:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
           f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", subbed, "-i", premix, "-filter_complex", f"[1:a]{ln2},aresample=48000[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", out], check=True)
    meta = {"ops": OPS, "total": round(total, 3), "starts": {k: round(v, 2) for k, v in starts.items()}, "talk_spans": talk_spans,
            "qte_success": qte_marks, "subtitles": subs}
    json.dump(meta, open(out + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({"total": meta["total"], "qte": qte_marks, "first_qte": qte_marks[0][1]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
