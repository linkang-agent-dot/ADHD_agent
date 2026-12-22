"""拼片接缝去穿帮：每个接缝①裁掉前段尾部「收住不动」和后段头部「静止起步」的帧，②插入 N 帧光流过渡（按运动方向补中间帧，不是叠化），
输出一份新 plan（裁过的段 + 过渡小段），交 x3_qte_audio_mix.py 混音。

用法：python x3_qte_seam_smooth.py <plan.json> <out_dir> [--n 5] [--max-head 8] [--max-tail 6]
- 说话段(talk)不裁头尾（台词/嘴型时刻已定）；其余段按运动量判静止：帧间差 < max(0.35, 0.45×该段中位运动) 记为静止。
- 段的 sfx delay 按裁掉的头部时长前移。过渡段 kind=bridge、无声。
- 过渡帧：cv2 DIS 光流 A→B / B→A，第 k 帧 t=k/(N+1)，A 前推 t、B 回推 (1-t)，按 (1-t, t) 混合。
为什么（2026-11-11）：用户看星璃 v0.5「衔接帧穿帮感比较强」——每段都从静止首帧起步，接缝处动作「停一下再起」，色差/MAD 量不出来但人眼一眼看穿。
"""
import argparse
import io
import json
import os
import subprocess

import cv2
import numpy as np


def nframes(p):
    return int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-count_frames", "-show_entries",
                               "stream=nb_read_frames", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip())


def frames(p, w=720, h=1280, vf_extra=""):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-an", "-vf", f"scale={w}:{h}{vf_extra},format=bgr24", "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    n = len(raw) // (w * h * 3)
    return np.frombuffer(raw[: n * w * h * 3], np.uint8).reshape(n, h, w, 3)


def motion(p):
    F = frames(p, 180, 320).astype(np.float32).mean(-1)
    return np.abs(np.diff(F, axis=0)).mean(axis=(1, 2))


def count_still(m, from_end, cap):
    thr = max(0.35, 0.45 * float(np.median(m))) if len(m) else 0.35
    seq = m[::-1] if from_end else m
    k = 0
    for x in seq:
        if x < thr and k < cap:
            k += 1
        else:
            break
    return k


def morph(a, b, n):
    ga, gb = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), cv2.cvtColor(b, cv2.COLOR_BGR2GRAY)
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    fab, fba = dis.calc(ga, gb, None), dis.calc(gb, ga, None)
    h, w = ga.shape
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    out = []
    for k in range(1, n + 1):
        t = k / (n + 1)
        wa = cv2.remap(a, gx - t * fba[..., 0], gy - t * fba[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        wb = cv2.remap(b, gx - (1 - t) * fab[..., 0], gy - (1 - t) * fab[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        out.append(cv2.addWeighted(wa, 1 - t, wb, t, 0))
    return out


def write_clip(fr, path, fps=24):
    h, w = fr[0].shape[:2]
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
                          "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for f in fr:
        p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()


def one_frame(p, idx):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-an", "-vf", f"select=eq(n\\,{idx}),scale=720:1280,format=bgr24",
                          "-frames:v", "1", "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(raw[: 720 * 1280 * 3], np.uint8).reshape(1280, 720, 3).copy()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan"); ap.add_argument("out_dir")
    ap.add_argument("--n", type=int, default=5)
    ap.add_argument("--max-head", type=int, default=8)
    ap.add_argument("--max-tail", type=int, default=6)
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    plan = json.load(io.open(a.plan, encoding="utf-8"))
    segs = plan["segments"]
    info = []
    for i, s in enumerate(segs):
        v, n = s["video"], nframes(s["video"])
        m = motion(v)
        talk = s["kind"] == "talk"
        head = 0 if (i == 0 or talk) else count_still(m, False, a.max_head)
        tail = 0 if (i == len(segs) - 1 or talk) else count_still(m, True, a.max_tail)
        info.append((n, head, tail))
    new = []
    for i, s in enumerate(segs):
        n, head, tail = info[i]
        v = s["video"]
        if head or tail:
            o = os.path.join(a.out_dir, os.path.basename(v).replace(".mp4", f"_h{head}t{tail}.mp4"))
            t0, t1 = head / 24, (n - tail) / 24
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-vf", f"trim=start_frame={head}:end_frame={n - tail},setpts=PTS-STARTPTS",
                            "-af", f"atrim={t0}:{t1},asetpts=PTS-STARTPTS", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "192k", o], check=True)
            s = dict(s, video=o.replace("\\", "/"))
            if "sfx" in s:
                s["sfx"] = [dict(e, delay=max(0.0, e.get("delay", 0.0) - t0)) for e in s["sfx"]]
        if i > 0:
            pn, ph, pt = info[i - 1]
            A = one_frame(segs[i - 1]["video"], pn - pt - 1)
            B = one_frame(segs[i]["video"], head)
            mo = os.path.join(a.out_dir, f"seam{i:02d}_morph.mp4")
            write_clip(morph(A, B, a.n), mo)
            new.append({"video": mo.replace("\\", "/"), "kind": "bridge"})
        new.append(s)
        print(f"{i:2d} {os.path.basename(v)[:40]:40s} kind={s['kind']:6s} trim head {head} tail {info[i][2]}")
    plan["segments"] = new
    out = a.plan.replace(".json", "_seamsmooth.json")
    io.open(out, "w", encoding="utf-8").write(json.dumps(plan, ensure_ascii=False, indent=2))
    print("plan ->", out)


if __name__ == "__main__":
    main()
