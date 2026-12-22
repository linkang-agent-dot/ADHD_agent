# -*- coding: utf-8 -*-
"""传说动态卡面后处理：seedance 原片 -> 680x1024 / 24fps / 3s / h264 / yuv420p / 无音轨，叠传说金框 + 编号铭牌。
步骤：
 ①对位：seedance 出片相对首帧会有 ~1-8% 缩放和几像素平移（x3-media Gotcha 17e），用 SIFT 求「原片第 0 帧 -> 首帧」
   相似变换，整段每帧都按它反变换回首帧坐标（静↔动切换不跳位；边缘补出的 1-2% 落在金框下）。
 ②裁掉 make_video_tasks.py 补的左右 44px，缩 680x1024。
 ③时长：首尾帧双锁的原片本身就是一个完整循环（约 4s，首尾差小），整段等间隔重采样成 72 帧 = 3s@24fps，
   不截断，循环接缝 = 原片首尾差。（截 3s 窗口会把循环切断，实测接缝 16+。）
 ④逐帧叠 overlay（框静止）⑤ffmpeg 编码。
输出质检 JSON：接缝差、帧间运动量、首帧与静态卡面差。
用法：python -X utf8 video_post.py <原片.mp4> <首帧pad3x4.png> <输出.mp4> --serial "No. 03/15" [--static <静态卡面png>]
"""
import os, sys, argparse, subprocess, tempfile, json
import numpy as np
import cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import compose  # noqa

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("keyframe"); ap.add_argument("out")
ap.add_argument("--serial", default="No. 0001")
ap.add_argument("--static", default=None)
a = ap.parse_args()


def rd(p):
    return np.asarray(Image.open(p).convert("RGB"))[..., ::-1].copy()


def diff(x, y):
    return float(np.mean(np.abs(x.astype(np.float32) - y.astype(np.float32))))


cap = cv2.VideoCapture(a.src)
fps = cap.get(cv2.CAP_PROP_FPS) or 24
frames = []
while True:
    ok, f = cap.read()
    if not ok:
        break
    frames.append(f)
cap.release()
h0, w0 = frames[0].shape[:2]
kf = cv2.resize(rd(a.keyframe), (w0, h0), interpolation=cv2.INTER_AREA)

# ① 对位
sift = cv2.SIFT_create()
g1 = cv2.cvtColor(frames[0], cv2.COLOR_BGR2GRAY); g2 = cv2.cvtColor(kf, cv2.COLOR_BGR2GRAY)
k1, d1 = sift.detectAndCompute(g1, None); k2, d2 = sift.detectAndCompute(g2, None)
good = [m for m, n in cv2.BFMatcher().knnMatch(d1, d2, k=2) if m.distance < 0.7 * n.distance]
M, _ = cv2.estimateAffinePartial2D(np.float32([k1[m.queryIdx].pt for m in good]), np.float32([k2[m.trainIdx].pt for m in good]))
scale = float(np.hypot(M[0, 0], M[0, 1]))
raw_f0_kf = diff(frames[0], kf)
frames = [cv2.warpAffine(f, M, (w0, h0), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE) for f in frames]
aligned_f0_kf = diff(frames[0], kf)

# ② 去 padding + 缩放
pad = 44 * w0 / 768.0
x0, x1 = int(round(pad)), int(round(w0 - pad))
proc = [cv2.resize(f[:, x0:x1], (680, 1024), interpolation=cv2.INTER_AREA) for f in frames]

# ③ 整段重采样成 72 帧（末帧≈首帧，不取末帧本身，避免循环时重复一帧）
n = len(proc)
seg = [proc[min(n - 1, int(round(i * (n - 1) / 72)))] for i in range(72)]
seam = diff(seg[-1], seg[0])
motion = [round(diff(seg[i], seg[i + 6]), 2) for i in range(0, 66, 12)]

# ④ 叠框
ov = np.asarray(compose.overlay("legend", a.serial).resize((680, 1024), Image.LANCZOS)).astype(np.float32)
al = ov[..., 3:4] / 255.0
ov_bgr = ov[..., :3][..., ::-1]
tmp = tempfile.mkdtemp(prefix="vpost_")
for i, f in enumerate(seg):
    o = f.astype(np.float32) * (1 - al) + ov_bgr * al
    cv2.imwrite(os.path.join(tmp, f"{i:04d}.png"), o.clip(0, 255).astype(np.uint8))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "24", "-i", os.path.join(tmp, "%04d.png"), "-an",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "24", "-preset", "slow", "-movflags", "+faststart", a.out], check=True)
first = cv2.imread(os.path.join(tmp, "0000.png"))
Image.fromarray(first[..., ::-1]).save(os.path.splitext(a.out)[0] + "_首帧.png")
rep = {"src": os.path.basename(a.src), "src_size": [w0, h0], "src_frames": n, "src_sec": round(n / fps, 2),
       "align_scale": round(scale, 4), "align_shift": [round(float(M[0, 2]), 1), round(float(M[1, 2]), 1)],
       "f0_vs_keyframe_raw": round(raw_f0_kf, 2), "f0_vs_keyframe_aligned": round(aligned_f0_kf, 2),
       "loop_seam_diff": round(seam, 2), "motion_6f": motion, "size_bytes": os.path.getsize(a.out)}
if a.static:
    rep["first_vs_static_card"] = round(diff(first, rd(a.static)), 2)
print(json.dumps(rep, ensure_ascii=False))
