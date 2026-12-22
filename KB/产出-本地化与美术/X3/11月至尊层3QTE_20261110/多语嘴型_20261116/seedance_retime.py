# -*- coding: utf-8 -*-
"""Seedance 视频编辑输出 89 帧 → 原段 96 帧：保留全部真帧，只在均匀分布的 (96-n) 个位置插「运动补偿中间帧」。
为什么（11-16）：setpts+fps 拉帧 = 复制 7 帧（帧间运动 0 → 下一帧双倍跳），每 ~0.55s 一顿，是穿帮；
整段 minterpolate 不顿但每帧都是合成帧，脸部清晰度再掉 ~20%。
做法：minterpolate 到 48fps（偶数帧=原帧、奇数帧=中点），按位置挑。可选 --sharpen 补 Seedance 偏软（脸部 Laplacian 方差原片≈270、take≈150）。
用法: python seedance_retime.py in.mp4 out.mp4 [--frames 96] [--sharpen 0.0] [--ref seg.mp4]
  --ref = 送给 Seedance 的原段（96 帧）。给了就按画面内容做单调对齐（DP），在 Seedance 真正丢帧的位置插中间帧；
  ☠不给 ref 的「均匀插」实测会错位：艾琳娜 L1 在 2.29~2.33s 落后原片 1 帧、2.38s 追上 = 一顿（11-16）。
"""
import argparse, subprocess, json
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("dst")
ap.add_argument("--frames", type=int, default=96)
ap.add_argument("--ref", default=None)
ap.add_argument("--sharpen", type=float, default=0.0, help="unsharp 5x5 强度，0=不锐化")
a = ap.parse_args()
pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-count_frames", "-show_entries",
                                "stream=width,height,nb_read_frames", "-of", "json", a.src], capture_output=True, text=True).stdout)["streams"][0]
W, H, n = pr["width"], pr["height"], int(pr["nb_read_frames"])
need = a.frames - n


def small(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vf", "scale=72:128,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, 128, 72).astype(np.float32)


if a.ref and need > 0:
    R, T = small(a.ref)[:a.frames], small(a.src)
    C = np.abs(R[:, None] - T[None]).mean((2, 3))  # C[i,k] 原段第 i 帧 vs take 第 k 帧
    N, K = C.shape
    INF = 1e18
    D = np.full((N, K), INF); P = np.zeros((N, K), np.int8)
    D[0, 0] = C[0, 0]
    for i in range(1, N):
        stay = D[i - 1]
        adv = np.concatenate([[INF], D[i - 1, :-1]])
        P[i] = adv < stay
        D[i] = np.minimum(stay, adv) + C[i]
    k = K - 1; path = [k]
    for i in range(N - 1, 0, -1):
        k -= int(P[i, k]); path.append(k)
    path = path[::-1]
    # path[i] == path[i-1] ⇒ 原段第 i 帧是 Seedance 丢掉的那帧 ⇒ 用 path[i-1]→path[i-1]+1 的中点；
    # 但若第 i 帧其实更像 k 而 i-1 更像中点，二者等价（都是一真一插），取上一帧之后插
    ins = set(path[i - 1] for i in range(1, N) if path[i] == path[i - 1])
    print(json.dumps({"dp_cost_mean": round(float(np.mean([C[i, path[i]] for i in range(N)])), 2)}))
else:
    ins = set(int(round((m + 0.5) * (n - 1) / max(need, 1))) for m in range(need)) if need > 0 else set()
assert len(ins) == need, (n, need, sorted(ins))
vf = f"unsharp=5:5:{a.sharpen}:5:5:0" if a.sharpen > 0 else "null"
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.src, "-vf", "minterpolate=fps=48:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1",
                        "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)  # 流式：2k=原帧k，2k+1=k→k+1 中点
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
                        "-vf", vf, "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", "-an", a.dst], stdin=subprocess.PIPE)
out, i, last = 0, 0, None
while out < a.frames:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3:
        break
    last = buf
    if i % 2 == 0 or (i // 2) in ins:
        enc.stdin.write(buf); out += 1
    i += 1
while out < a.frames and last:  # 尾部不足用末帧补
    enc.stdin.write(last); out += 1
dec.stdout.close(); dec.wait(); enc.stdin.close(); enc.wait()
print(json.dumps({"src_frames": n, "mi_frames": i, "inserted_after": sorted(ins), "out_frames": out}))
