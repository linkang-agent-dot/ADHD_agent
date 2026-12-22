# -*- coding: utf-8 -*-
"""一条成片串联审片：L1 → QTE1 等待往返循环 → 成功接 L2 → QTE2 等待 … → 淡出。
用法：python build_chain.py <输出mp4> <条1.mp4>:<QTE类型>:<x>,<y>:<提示文字> [<条2.mp4>:...]
  QTE类型 = hold | swipe（swipe 的 x,y 为箭头起点，箭头向左下）；最后一条若不需要 QTE 写 none。
等待段：每条末尾 4s 内帧间变化最小的连续 1.5s（游戏内同理配置）；往返循环 LOOPS 次；成功=正放回到本条末帧，叠反应声+环境声。
声音：各条自带配音原样保留（每种语言整条生成，用户 11-11 定）；循环段只放轻环境声。
"""
import os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(os.path.dirname(HERE))
SND = os.path.join(B, "五语新造型", "声音")
REACT = os.path.join(SND, "heroclub_qte_react_amina_softlaugh_doubao_a.mp3")
AMB = os.path.join(SND, "heroclub_qte_amb_amina_boat_cloth_doubao_src.mp3")
FONT_B = r"C:\Windows\Fonts\msyhbd.ttc"
LOOPS, WIN = 2, 1.5
ENC = ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-r", "24"]


def run(c):
    subprocess.run(c, check=True)


def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)


def stillest(f):
    d = dur(f)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{d-4:.3f}", "-i", f, "-vf", "scale=90:160", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                         capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, 160, 90).astype(np.float32)
    s = np.abs(np.diff(a, axis=0)).mean(axis=(1, 2)); n = int(WIN * 24)
    best = min(range(0, len(s) - n + 1), key=lambda i: s[i:i + n].mean())
    st = d - 4 + best / 24
    return st, min(d, st + WIN), float(s[best:best + n].mean())


def qte_png(kind, x, y, label, out):
    from PIL import Image, ImageDraw, ImageFont
    import math
    W, H = 720, 1280
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT_B, 30)
    cx, cy = x * W, y * H; col = (255, 236, 180, 240)
    if kind == "hold":
        for r, a in ((72, 90), (58, 255)):
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 236, 180, a), width=6)
        d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=(255, 236, 180, 230)); tx, ty = cx - 40, cy - 112
    else:
        ex, ey = cx - 0.13 * W, cy + 0.24 * H
        d.line([(cx, cy), (ex, ey)], fill=col, width=10); ang = math.atan2(ey - cy, ex - cx)
        for s in (2.6, -2.6):
            d.line([(ex, ey), (ex - 44 * math.cos(ang + s * 0.3), ey - 44 * math.sin(ang + s * 0.3))], fill=col, width=10)
        tx, ty = cx + 120, cy + 0.1 * H
    tw = d.textlength(label, font=f)
    d.rounded_rectangle([tx - tw / 2 - 16, ty - 24, tx + tw / 2 + 16, ty + 24], 22, fill=(0, 0, 0, 140))
    d.text((tx - tw / 2, ty - 20), label, font=f, fill=(255, 255, 255, 255))
    im.save(out)


def main():
    out = sys.argv[1]; specs = sys.argv[2:]
    tmp = os.path.join(HERE, "_chain_tmp"); os.makedirs(tmp, exist_ok=True)
    vparts, aparts, events, t = [], [], [], 0.0
    for k, sp in enumerate(specs):
        f, kind, xy, label = sp.split(":", 3) if sp.count(":") >= 3 else (sp.split(":")[0], "none", "0,0", "")
        f = os.path.join(HERE, f)
        main_v = os.path.join(tmp, f"{k}_main.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-i", f, *ENC, "-c:a", "aac", "-ar", "48000", "-ac", "2", main_v])
        vparts.append(main_v); d = dur(main_v)
        if kind == "none":
            t += d; continue
        w0, w1, still = stillest(f)
        seg = os.path.join(tmp, f"{k}_seg.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{w0:.3f}", "-to", f"{w1:.3f}", "-i", f, "-an", *ENC, seg])
        tail = os.path.join(tmp, f"{k}_tail.mp4")   # 等待段终点→本条末帧（循环结束后正放回末帧）
        ov = os.path.join(tmp, f"{k}_qte.png"); x, y = map(float, xy.split(",")); qte_png(kind, x, y, label, ov)
        pp = os.path.join(tmp, f"{k}_pp.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-i", seg, "-loop", "1", "-i", ov, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-filter_complex",
             "[0:v]split[f][r0];[r0]reverse[r];[r][f]concat=n=2:v=1[c];[c][1:v]overlay=0:0:shortest=1[v]",
             "-map", "[v]", "-map", "2:a", "-shortest", *ENC, "-c:a", "aac", pp])
        wait_start = t + w0          # 原片里等待段起点（第一次正放已在 main 里播过）
        t += d
        for _ in range(LOOPS):
            vparts.append(pp); t += dur(pp)
        # 循环最后停在 w1（正放终点）；若 w1 不是末帧，再正放到末帧
        if d - w1 > 0.05:
            run(["ffmpeg", "-v", "error", "-y", "-ss", f"{w1:.3f}", "-i", f, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a",
                 "-shortest", *ENC, "-c:a", "aac", tail]); vparts.append(tail); t += dur(tail)
        events.append({"clip": os.path.basename(f), "wait": [round(w0, 2), round(w1, 2)], "stillness": round(still, 2),
                       "loop_from": round(wait_start, 2), "success_at": round(t, 2), "qte": kind})
    lst = os.path.join(tmp, "list.txt"); open(lst, "w", encoding="utf-8").write("".join(f"file '{p}'\n" for p in vparts))
    base = os.path.join(tmp, "base.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, *ENC, "-c:a", "aac", "-ar", "48000", base])
    total = dur(base)
    ins, fc, lab = ["-i", base], [], ["[0:a]"]
    for i, e in enumerate(events):
        ms = int(e["success_at"] * 1000); a = 1 + 2 * i
        ins += ["-i", REACT, "-i", AMB]
        fc.append(f"[{a}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[r{i}]")
        fc.append(f"[{a+1}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:2,afade=t=out:st=1.3:d=0.7,adelay={ms}|{ms},volume=1.6[m{i}]")
        lab += [f"[r{i}]", f"[m{i}]"]
    fc.append("".join(lab) + f"amix=inputs={len(lab)}:duration=first:normalize=0,afade=t=out:st={total-0.8:.2f}:d=0.8,loudnorm=I=-20:TP=-1.5:LRA=11[a]")
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[a]",
         "-vf", f"fade=t=out:st={total-0.8:.2f}:d=0.8", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-c:a", "aac", "-b:a", "192k", out])
    import json
    json.dump({"total": round(total, 2), "events": events}, open(out + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(out, round(total, 2), events)


if __name__ == "__main__":
    main()
