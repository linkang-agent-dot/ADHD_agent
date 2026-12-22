# -*- coding: utf-8 -*-
"""R6 中文整片总装（审片用）：15 段串联 + 逐段对上一段真实末帧校色 + BGM 全程(说话轻压0.7) + 3 处 QTE（等待只播 1 遍、叠示意提示、末尾成功反应声+环境声）+ 两遍 loudnorm -20 LUFS。
用法：python build_r6_zh.py <输出mp4>
复用 ..\\五语新造型\\mix_listen_zh.py 的 norm/dur（短对白段不能动态 loudnorm，会吞尾）。
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(B, "五语新造型"))
from mix_listen_zh import norm, dur  # noqa: E402

SEG = os.path.join(HERE, "段")
SND = os.path.join(B, "五语新造型", "声音")
TMP = os.path.join(HERE, "总装_tmp")
FONT = r"C:\Windows\Fonts\msyhbd.ttc"
BGM = os.path.join(SND, "heroclub_qte_bgm_amina_sunset_doubao_src.mp3")
AMB = os.path.join(SND, "heroclub_qte_amb_amina_boat_cloth_doubao_src.mp3")
REACT = {"Q1": (os.path.join(SND, "heroclub_qte_react_amina_softlaugh_doubao_a.mp3"), 1.0),
         "Q2": (os.path.join(SND, "heroclub_qte_react_amina_softlaugh_doubao_b.mp3"), 1.0),
         "Q3": (os.path.join(SND, "heroclub_qte_react_amina_softlaugh_doubao_b.mp3"), 0.6)}
# QTE 示意（归一化坐标，按各等待段末帧摆位；正式 QTE 图形由 3c 播放组件出，这里只示意）
QTE = {"W1": ("Q1", "hold", (0.30, 0.80), "长按 · 扶住她的腰"),
       "W2": ("Q2", "swipe", ((0.27, 0.44), (0.14, 0.70)), "下滑 · 拨开衬衫"),
       "W3": ("Q3", "hold", (0.76, 0.50), "长按 · 迎上去")}
DISSOLVE = {"A4"}   # 画风回正交界（A4 首帧=T3 末帧经 gpt 回正）：开头 0.3s 叠上一段真实末帧淡出
CHAIN = ["A1", "T1", "A2", "T2", "W1", "A3", "T3", "A4", "T4", "W2", "A5", "T5", "W3", "A6", "T6"]


def overlay_png(key, out):
    from PIL import Image, ImageDraw, ImageFont
    W, H = 720, 1280
    _, kind, pos, label = QTE[key]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, 34)
    if kind == "hold":
        x, y = pos[0] * W, pos[1] * H
        for r, a in ((70, 90), (56, 255)):
            d.ellipse([x - r, y - r, x + r, y + r], outline=(255, 236, 180, a), width=6)
        d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=(255, 236, 180, 230))
        tx, ty = x, y + 96
    else:
        (x0, y0), (x1, y1) = [(p[0] * W, p[1] * H) for p in pos]
        d.line([(x0, y0), (x1, y1)], fill=(255, 236, 180, 240), width=10)
        import math
        ang = math.atan2(y1 - y0, x1 - x0)
        for s in (2.6, -2.6):
            d.line([(x1, y1), (x1 - 44 * math.cos(ang + s * 0.3), y1 - 44 * math.sin(ang + s * 0.3))], fill=(255, 236, 180, 240), width=10)
        tx, ty = (x0 + x1) / 2 + 150, (y0 + y1) / 2
    tw = d.textlength(label, font=f)
    d.rounded_rectangle([tx - tw / 2 - 16, ty - 26, tx + tw / 2 + 16, ty + 26], 22, fill=(0, 0, 0, 140))
    d.text((tx - tw / 2, ty - 22), label, font=f, fill=(255, 255, 255, 255))
    im.save(out)


def yavg_png(p):
    import numpy as np
    from PIL import Image
    a = np.asarray(Image.open(p).convert("RGB"), np.float32)
    return float((a @ np.array([0.299, 0.587, 0.114], np.float32)).mean())


def luma_bridge(src, dst, prev_png, static):
    """切点亮度桥接：本段首帧 Y 对齐上一段真实末帧 Y。
    static（说话/等待，机位锁定）=整段同一增益；动作段=增益在开头 24 帧线性回到 1（保留段内真实明暗变化）。
    ☠ 11-10 R6 v1 实测：只做上部 40% 通道校色，整帧 Y 在 T4→W2 / T5→W3 等切点仍跳 3~5。"""
    import numpy as np
    W, H = 720, 1280
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    w = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
                          "-i", src, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "copy", dst],
                         stdin=subprocess.PIPE)
    target, g0, i = yavg_png(prev_png), None, 0
    wts = np.array([0.299, 0.587, 0.114], np.float32)
    while True:
        buf = p.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32)
        if g0 is None:
            g0 = min(1.15, max(0.85, target / max(1.0, float((f @ wts).mean()))))
        g = g0 if static else 1 + (g0 - 1) * max(0.0, 1 - i / 24)
        w.stdin.write(np.clip(f * g, 0, 255).astype(np.uint8).tobytes())
        i += 1
    w.stdin.close(); p.wait(); w.wait()
    return round(g0 or 1.0, 4)


def main():
    out = sys.argv[1]
    os.makedirs(TMP, exist_ok=True)
    parts, t, talk_spans, qte_marks, prev_last, gains = [], 0.0, [], [], None, {}
    for i, name in enumerate(CHAIN):
        src = os.path.join(SEG, name + ".mp4")
        talk = name.startswith("T")
        dst = os.path.join(TMP, f"{i:02d}_{name}.mov")
        norm(src, dst, talk, prev_last)
        if prev_last:
            raw = os.path.join(TMP, f"{i:02d}_{name}_pre.mov")
            os.replace(dst, raw)
            gains[name] = luma_bridge(raw, dst, prev_last, static=not name.startswith("A"))
            if name in DISSOLVE:
                raw2 = os.path.join(TMP, f"{i:02d}_{name}_prex.mov")
                os.replace(dst, raw2)
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw2, "-loop", "1", "-t", "0.5", "-i", prev_last, "-filter_complex",
                                "[1:v]scale=720:1280,format=rgba,fade=t=out:st=0:d=0.3:alpha=1[o];[0:v][o]overlay=0:0:eof_action=pass[v]",
                                "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "copy", dst], check=True)
        if name in QTE:   # 叠 QTE 示意（等待段只播 1 遍）
            ov = os.path.join(TMP, f"{name}_qte.png")
            overlay_png(name, ov)
            dst2 = os.path.join(TMP, f"{i:02d}_{name}_qte.mov")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", dst, "-loop", "1", "-i", ov, "-filter_complex",
                            "[1:v]format=rgba,fade=t=in:st=0.4:d=0.4:alpha=1[o];[0:v][o]overlay=0:0:shortest=1[v]",
                            "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "copy", dst2], check=True)
            dst = dst2
        prev_last = os.path.join(TMP, f"{i:02d}_{name}_last.png")
        # 校色基准取「未叠提示」的真实末帧
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.06", "-i", os.path.join(TMP, f"{i:02d}_{name}.mov"),
                        "-frames:v", "1", "-update", "1", prev_last], check=True)
        d = dur(dst)
        if talk:
            talk_spans.append((round(t, 3), round(t + d, 3)))
        if name in QTE:
            qte_marks.append((QTE[name][0], round(t + d - 0.15, 3)))   # 等待播完=玩家完成 QTE
        parts.append(dst)
        t += d
    total = t
    lst = os.path.join(TMP, "list.txt")
    open(lst, "w", encoding="utf-8").write("".join(f"file '{p}'\n" for p in parts))
    base = os.path.join(TMP, "base.mov")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-crf", "18", "-r", "24", "-c:a", "pcm_s16le", base], check=True)
    DUCK = 0.7
    expr = "1"
    for a, b in talk_spans:
        expr = (f"if(between(t,{a-0.3:.3f},{b+0.3:.3f}),"
                f"max({DUCK},1-{1-DUCK:.2f}*min(min(1,(t-({a-0.3:.3f}))/0.3),min(1,({b+0.3:.3f}-t)/0.3))),{expr})")
    inputs = ["-i", base, "-i", BGM]
    fc = [f"[1:a]aloop=loop=-1:size=2e9,atrim=0:{total:.3f},asetpts=PTS-STARTPTS,volume='{expr}':eval=frame,"
          f"volume=0.22,afade=t=in:d=0.8,afade=t=out:st={max(0, total-1.2):.3f}:d=1.2[bgm]"]
    labels = ["[0:a]", "[bgm]"]
    k = 2
    for q, at in qte_marks:
        f, vol = REACT[q]
        ms = int(at * 1000)
        inputs += ["-i", f, "-i", AMB]
        fc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms},volume={vol}[r{k}]")
        fc.append(f"[{k+1}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:2.5,afade=t=out:st=1.8:d=0.7,adelay={ms}|{ms},volume=2.0[m{k}]")
        labels += [f"[r{k}]", f"[m{k}]"]
        k += 2
    fc.append("".join(labels) + f"amix=inputs={len(labels)}:duration=first:normalize=0[a]")
    premix = os.path.join(TMP, "premix.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", ";".join(fc), "-map", "[a]",
                    "-c:a", "pcm_s16le", "-ar", "48000", premix], check=True)
    log = subprocess.run(["ffmpeg", "-v", "info", "-i", premix, "-af", "loudnorm=I=-20:TP=-1.5:LRA=11:print_format=json",
                          "-f", "null", "-"], capture_output=True, text=True, errors="replace").stderr
    m = json.loads(log[log.rindex("{"):log.rindex("}") + 1])
    ln2 = (f"loudnorm=I=-20:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
           f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", base, "-i", premix, "-filter_complex", f"[1:a]{ln2},aresample=48000[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", out], check=True)
    meta = {"chain": CHAIN, "total": round(total, 3), "talk_spans": talk_spans, "qte_success": qte_marks,
            "loudness_in": m["input_i"], "luma_gain": gains, "bgm": os.path.basename(BGM)}
    json.dump(meta, open(out + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(meta, ensure_ascii=False))


if __name__ == "__main__":
    main()
