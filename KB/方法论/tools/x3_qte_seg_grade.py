"""QTE 拼片逐段统一色调：以一个参考段为全局基准，按「背景区」的 Lab 统计把每段的白平衡/色相/饱和度/对比度对齐，亮度只部分对齐、不整体压暗。
再出每个接缝「修前/修后」色差表（接缝前后各 1 帧，全帧 Lab 均值 ΔE76）。

用法：python x3_qte_seg_grade.py <plan.json> <out_dir> [--ref 0] [--L-strength 0.5] [--report seams.md]
- 背景区：左上/右上两块（720x1280 坐标 x<130 或 x>590，y<520），尽量避开人物，免得「露肤变多」被当成偏色。
- 每段：a*/b* 均值平移到参考段（白平衡/色相）；色度按背景 chroma 比缩放（0.85–1.15）；L 的对比度(std)按比对齐（0.9–1.1），
  L 均值只对齐 L-strength（默认 0.5），差 <2 不动。段首、段尾各算一组参数，段内线性过渡（纠正生成模型的段内漂移，接缝两边都贴基准）。
- 输出：out_dir/<原名>_graded.mp4，并写一份新 plan（*_graded.json）。
为什么（2026-11-11）：用户看星璃 v0.5「视频拼接之后的色调变化太明显」——前段偏暖偏暗、后段偏亮偏冷、吻特写又一个色调；
又说过「亮度不用改」（不许整片压暗）。所以只统一段间色调，亮度只半量对齐。
"""
import argparse
import io
import json
import os
import subprocess

import cv2
import numpy as np


def read_frames(p, step=1, w=360, h=640):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-an", "-vf", f"scale={w}:{h},format=bgr24", "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    n = len(raw) // (w * h * 3)
    return np.frombuffer(raw[: n * w * h * 3], np.uint8).reshape(n, h, w, 3)[::step]


def lab(f):
    return cv2.cvtColor(f, cv2.COLOR_BGR2LAB).astype(np.float32)  # L 0-255, a/b offset 128


MASK = np.zeros((640, 360), bool)
MASK[:260, :65] = True
MASK[:260, 295:] = True


def seg_stats(p, part="all"):
    F = read_frames(p, step=1)
    n = len(F)
    end = n - 16 if n > 40 else n          # 避开段尾淡出/特写收尾
    if part == "start":
        F = F[:12]
    elif part == "end":
        F = F[max(0, end - 12):end]
    else:
        F = F[:end:6]
    L = np.stack([lab(f)[MASK] for f in F]).reshape(-1, 3)
    a, b = L[:, 1] - 128, L[:, 2] - 128
    return dict(L=float(L[:, 0].mean()), Ls=float(L[:, 0].std()), a=float(a.mean()), b=float(b.mean()),
                c=float(np.sqrt(a ** 2 + b ** 2).mean()))


def apply(src, dst, P0, P1=None):
    w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height",
                                    "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip().split(","))
    fps = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0",
                          src], capture_output=True, text=True).stdout.strip()
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", fps, "-i", "-",
                            "-i", src, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p",
                            "-c:a", "copy", dst], stdin=subprocess.PIPE)
    n = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-count_frames", "-show_entries",
                            "stream=nb_read_frames", "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip())
    k = 0
    while True:
        buf = dec.stdout.read(w * h * 3)
        if len(buf) < w * h * 3:
            break
        t = min(1.0, k / max(n - 1, 1)); k += 1
        P = P0 if P1 is None else {q: P0[q] + (P1[q] - P0[q]) * t for q in P0}
        f = lab(np.frombuffer(buf, np.uint8).reshape(h, w, 3))
        Lc = f[..., 0]
        f[..., 0] = (Lc - P["Lm"]) * P["Lk"] + P["Lm"] + P["Ld"]
        a = (f[..., 1] - 128 - P["am"]) * P["ck"] + P["am"] + P["ad"]
        b = (f[..., 2] - 128 - P["bm"]) * P["ck"] + P["bm"] + P["bd"]
        f[..., 1], f[..., 2] = a + 128, b + 128
        out = cv2.cvtColor(np.clip(f, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
        enc.stdin.write(out.tobytes())
    enc.stdin.close(); enc.wait(); dec.wait()


def edge_lab(p, last):
    if last:
        n = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-count_frames", "-show_entries",
                                "stream=nb_read_frames", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip())
        vf = f"select=eq(n\\,{n - 1}),scale=360:640,format=bgr24"
    else:
        vf = "select=eq(n\\,0),scale=360:640,format=bgr24"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-an", "-vf", vf, "-frames:v", "1", "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    f = lab(np.frombuffer(raw[: 360 * 640 * 3], np.uint8).reshape(640, 360, 3))
    return np.array([f[..., 0].mean() * 100 / 255, f[..., 1].mean() - 128, f[..., 2].mean() - 128])


def seam_table(vids):
    rows = []
    for i in range(1, len(vids)):
        a, b = edge_lab(vids[i - 1], True), edge_lab(vids[i], False)
        rows.append((os.path.basename(vids[i - 1]), os.path.basename(vids[i]), float(np.linalg.norm(a - b)), b - a))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan"); ap.add_argument("out_dir")
    ap.add_argument("--ref", type=int, default=0)
    ap.add_argument("--L-strength", type=float, default=0.5)
    ap.add_argument("--report")
    ap.add_argument("--static", default="", help="逗号分隔段号：这些段整段只用段首参数（推镜到特写等内容剧变的段，段尾背景不可比）")
    ap.add_argument("--raise-only", action="store_true", help="亮度只往上提到基准、不往下压（用户：亮度不用改/别压暗）")
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    plan = json.load(io.open(a.plan, encoding="utf-8"))
    vids = [s["video"] for s in plan["segments"]]
    r = seg_stats(vids[a.ref])
    before = seam_table(vids)
    out = []
    print(f"{'segment':42s}  dL    da    db   chroma×  Lstd×")
    def params(x):
        dL = r["L"] - x["L"]
        return dict(Lm=x["L"], Lk=float(np.clip(r["Ls"] / max(x["Ls"], 1e-3), 0.9, 1.1)),
                    Ld=(max(0.0, dL) if a.raise_only else dL) * a.L_strength,
                    am=x["a"], bm=x["b"], ad=r["a"] - x["a"], bd=r["b"] - x["b"],
                    ck=float(np.clip(r["c"] / max(x["c"], 1e-3), 0.85, 1.15)))
    static = {int(x) for x in a.static.split(",") if x.strip()}
    for idx, (s, v) in enumerate(zip(plan["segments"], vids)):
        P0 = params(seg_stats(v, "start"))
        P1 = P0 if idx in static else params(seg_stats(v, "end"))
        P = P0
        o = os.path.join(a.out_dir, os.path.basename(v).replace(".mp4", "_graded.mp4"))
        apply(v, o, P0, P1)  # 段首/段尾各自对齐基准、段内线性过渡：纠正段内漂移，接缝两侧都贴基准，不会产生新台阶
        s["video"] = o.replace("\\", "/")
        out.append(o)
        print(f"{os.path.basename(v)[:42]:42s} {P['Ld']:+5.1f} {P['ad']:+5.1f} {P['bd']:+5.1f}  {P['ck']:.2f}    {P['Lk']:.2f}")
    after = seam_table(out)
    np_ = a.plan.replace(".json", "_graded.json")
    io.open(np_, "w", encoding="utf-8").write(json.dumps(plan, ensure_ascii=False, indent=2))
    lines = ["| # | 接缝（前段 → 后段） | 修前 ΔE | 修后 ΔE | 修后 ΔL/Δa/Δb |", "|---|---|---|---|---|"]
    for k, (b0, a0) in enumerate(zip(before, after), 1):
        d = a0[3]
        lines.append(f"| {k} | {b0[0][:30]} → {b0[1][:30]} | {b0[2]:.1f} | {a0[2]:.1f}{' ⚠' if a0[2] >= 3 else ''} | {d[0]:+.1f}/{d[1]:+.1f}/{d[2]:+.1f} |")
    txt = "\n".join(lines)
    print(txt)
    if a.report:
        io.open(a.report, "w", encoding="utf-8").write(txt + "\n")
    print("plan ->", np_)


if __name__ == "__main__":
    main()
