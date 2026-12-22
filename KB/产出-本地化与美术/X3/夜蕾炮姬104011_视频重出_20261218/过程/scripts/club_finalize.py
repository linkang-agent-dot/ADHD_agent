# -*- coding: utf-8 -*-
r"""俱乐部部位视频：品红幕源片 → 对齐到共用首帧（SIFT 相似变换，9 支共用同一套「首帧→810x1080」缩放平移）
→ 本地按颜色解混抠像（不走任何 AI 抠像）→ SBS 1620x1080 / 30fps / High@L4.0 refs1 / 无音轨，左半预乘黑、右半 alpha。
用法: python club_finalize.py <源片.mp4> <首帧.png> <输出_sbs.mp4> [--lo 0.10] [--hi 0.50] [--crf 24] [--no-align]"""
import argparse, subprocess, sys, os, json
import cv2, numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
FF = r"C:\x3-project\client\Tools\VideoTools\ffmpeg\ffmpeg.exe"
ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("anchor"); ap.add_argument("dst")
ap.add_argument("--lo", type=float, default=0.10); ap.add_argument("--hi", type=float, default=0.50)
ap.add_argument("--crf", default="24"); ap.add_argument("--no-align", action="store_true")
ap.add_argument("--half", default="810x1080")
a = ap.parse_args()
hw, hh = [int(x) for x in a.half.split("x")]
anc = cv2.imdecode(np.fromfile(a.anchor, np.uint8), cv2.IMREAD_COLOR); AH, AW = anc.shape[:2]
cap = cv2.VideoCapture(a.src); fps = cap.get(5) or 24
frames = []
while True:
    ok, f = cap.read()
    if not ok: break
    frames.append(f)
f0 = frames[0]; H, W = f0.shape[:2]
# 1) 源片首帧 → 首帧坐标
if a.no_align:
    M = np.float32([[AW / W, 0, 0], [0, AH / H, 0]])
else:
    g0 = cv2.cvtColor(cv2.resize(f0, (AW, int(round(H * AW / W)))), cv2.COLOR_BGR2GRAY)
    pre = np.float32([[AW / W, 0, 0], [0, AW / W, 0]])
    ga = cv2.cvtColor(anc, cv2.COLOR_BGR2GRAY)
    sift = cv2.SIFT_create(4000)
    k1, d1 = sift.detectAndCompute(g0, None); k2, d2 = sift.detectAndCompute(ga, None)
    mt = cv2.BFMatcher().knnMatch(d1, d2, k=2)
    good = [m for m, n in mt if m.distance < 0.7 * n.distance]
    p1 = np.float32([k1[m.queryIdx].pt for m in good]); p2 = np.float32([k2[m.trainIdx].pt for m in good])
    A, inl = cv2.estimateAffinePartial2D(p1, p2, ransacReprojThreshold=2.0)
    M = (np.vstack([A, [0, 0, 1]]) @ np.vstack([pre, [0, 0, 1]]))[:2].astype(np.float32)
    sc = float(np.hypot(A[0, 0], A[0, 1]))
    print(f"align: matches={len(good)} inliers={int(inl.sum())} scale={sc:.4f} tx={A[0,2]:.1f} ty={A[1,2]:.1f}")
# 2) 首帧坐标 → 半幅（共用：1080x1440 → 810x1080 = ×0.75）
S = np.float32([[hw / AW, 0, 0], [0, hh / AH, 0], [0, 0, 1]])
Mt = (S @ np.vstack([M, [0, 0, 1]]))[:2].astype(np.float32)
k = 24
K = np.concatenate([f0[:k, :k], f0[:k, -k:], f0[-k:, :k], f0[-k:, -k:]]).reshape(-1, 3).astype(np.float32).mean(0)
assert min(K[0], K[2]) > K[1] + 60, f"不是品红幕 BGR={K}"
def ex(f): return np.minimum(f[..., 0], f[..., 2]) - f[..., 1]
kex = float(min(K[0], K[2]) - K[1])
print(f"key BGR={K.round(0)} src={W}x{H}@{fps:.2f} frames={len(frames)}")
enc = [FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{hw*2}x{hh}", "-r", str(fps), "-i", "-",
       "-vf", "fps=30,format=yuv420p", "-an", "-c:v", "libx264", "-crf", a.crf, "-preset", "slower",
       "-profile:v", "high", "-level", "4.0", "-refs", "1", "-movflags", "+faststart", a.dst]
p = subprocess.Popen(enc, stdin=subprocess.PIPE)
for f in frames:
    f = cv2.warpAffine(f, Mt, (hw, hh), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_CONSTANT, borderValue=K.tolist()).astype(np.float32)
    al = 1.0 - np.clip((ex(f) - a.lo * kex) / ((a.hi - a.lo) * kex), 0, 1)
    safe = np.maximum(al, 1e-3)[..., None]
    col = np.clip((f - (1 - al)[..., None] * K[None, None, :]) / safe, 0, 255)
    sp = np.clip(np.minimum(col[..., 0], col[..., 2]) - col[..., 1] - 4, 0, None)   # 去品红溢（阈值 4：银发发梢不泛粉）
    col[..., 0] -= sp; col[..., 2] -= sp
    al = np.where(al < 0.06, 0, al)
    left = (col * al[..., None]).astype(np.uint8)
    right = np.repeat((al * 255).astype(np.uint8)[..., None], 3, -1)
    p.stdin.write(np.hstack([left, right]).tobytes())
p.stdin.close(); p.wait()
c = cv2.VideoCapture(a.dst)
print(f"{os.path.basename(a.dst)} {int(c.get(3))}x{int(c.get(4))} {c.get(5):.0f}fps frames={int(c.get(7))} {os.path.getsize(a.dst)/1024:.0f}KB")
