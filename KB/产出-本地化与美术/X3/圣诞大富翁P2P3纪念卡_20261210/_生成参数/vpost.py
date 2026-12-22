# -*- coding: utf-8 -*-
"""seadance 源片 -> 纪念卡动态卡面（照 1085：680x1024 / 24fps / 97 帧 / h264 yuv420p / 无音轨）
用法: python vpost.py <src.mp4> <static_680x1024.png> <out.mp4> <qc_dir>
步骤: 去掉首帧左右补边(44/768) -> 缩到 680x1024 -> 在全片里找 97 帧窗口, 使 首尾差 + 首帧与静态差 最小 -> 编码 -> 质检"""
import os, subprocess, sys, json
import numpy as np
from PIL import Image

src, static, out, qc = sys.argv[1:5]
os.makedirs(qc, exist_ok=True)
N = 97
info = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'json', src], capture_output=True, text=True).stdout)['streams'][0]
W, H = info['width'], info['height']
ZOOM = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0  # seadance 相对首帧的整体放大（align.py 测得）
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', 'fps=24', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
fr0 = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
st = np.asarray(Image.open(static).convert('RGB')).astype(np.float32)
# 外框覆盖蒙版：外缘环带 + 四角 + 上下中宝石，羽化
from PIL import ImageDraw, ImageFilter
m = Image.new('L', (680, 1024), 0); d = ImageDraw.Draw(m)
d.rectangle([0, 0, 679, 1023], fill=255); d.rectangle([30, 30, 649, 993], fill=0)
for box in [(0, 0, 100, 100), (580, 0, 679, 100), (0, 924, 100, 1023), (580, 924, 679, 1023), (255, 0, 425, 72), (255, 945, 425, 1023)]:
    d.rectangle(box, fill=255)
mask = (np.asarray(m.filter(ImageFilter.GaussianBlur(5))).astype(np.float32) / 255.0)[..., None]
sc = ZOOM; w = W * sc; h = H * sc
padn = int(max(w - W, h - H) / 2) + 4
out_frames = []
for f in fr0:
    fp = np.pad(f, ((padn, padn), (padn, padn), (0, 0)), mode='edge')
    x0 = (W - w) / 2 + padn; y0 = (H - h) / 2 + padn
    g = Image.fromarray(fp).crop((round(x0), round(y0), round(x0 + w), round(y0 + h))).resize((768, 1024), Image.LANCZOS)
    g = np.asarray(g)[:, 44:724].astype(np.float32)
    out_frames.append((g * (1 - mask) + st * mask).astype(np.uint8))
fr = np.stack(out_frames)
small = fr[:, ::4, ::4].astype(np.float32); sts = st[::4, ::4]
def bmax(a, b):  # 全分辨率 16px 块平均差的最大值：抓眨眼这种小区域变化
    d = np.abs(a.astype(np.float32) - b).mean(axis=2)[:1024, :672]
    return d.reshape(64, 16, 42, 16).mean(axis=(1, 3)).max()
cands = []
for s in range(0, len(fr) - N + 1):
    fl = np.abs(small[s] - small[s + N - 1]).mean(); fs = np.abs(small[s] - sts).mean()
    cands.append((bmax(fr[s], st) + bmax(fr[s + N - 1], st), fl, s, fs))
lim = min(c[0] for c in cands) * 1.15  # 首尾两帧都要和静态最像（睁眼、手位不变）
best = min(((c[1], c[2], c[1], c[3]) for c in cands if c[0] <= lim))
_, s, fl, fs = best
RS = len(sys.argv) > 6 and sys.argv[6] == 'rs'
if RS:  # 整段匀速重采样成 N 帧：首帧=关键帧，尾帧=源片末帧（seadance 首尾帧同图，天然回到起点）
    idx = np.round(np.linspace(0, len(fr) - 1, N)).astype(int)
    clip = fr[idx]; s = 'rs'
    fl = float(np.abs(small[idx[0]] - small[idx[-1]]).mean()); fs = float(np.abs(small[0] - sts).mean())
elif len(sys.argv) > 6:  # 强制起点
    s = int(sys.argv[6]); fl = float(np.abs(small[s] - small[s + N - 1]).mean()); fs = float(np.abs(small[s] - sts).mean())
if not RS:
    clip = fr[s:s + N]
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '680x1024', '-r', '24', '-i', '-', '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
p.stdin.write(clip.tobytes()); p.stdin.close(); p.wait()
# 质检
c = clip.astype(np.float32)
ring = np.ones((1024, 680), bool); ring[36:-36, 36:-36] = False
ring_static = np.abs(c[0][ring] - st[ring]).mean()
ring_drift = max(np.abs(c[i][ring] - c[0][ring]).mean() for i in range(0, N, 8))
motion = [np.abs(c[i] - c[i + 12]).mean() for i in range(0, N - 12, 12)]
res = dict(src_frames=len(fr), start=s, first_last=round(float(fl), 2), first_static=round(float(fs), 2), ring_vs_static=round(float(ring_static), 2), ring_drift=round(float(ring_drift), 2), motion_mean=round(float(np.mean(motion)), 2), motion_min=round(float(np.min(motion)), 2), size_kb=os.path.getsize(out) // 1024)
print(json.dumps(res))
sheet = Image.new('RGB', (340 * 4, 512))
for k, img in enumerate([st, c[0], c[N // 2], c[-1]]):
    sheet.paste(Image.fromarray(img.astype(np.uint8)).resize((340, 512)), (k * 340, 0))
sheet.save(os.path.join(qc, os.path.splitext(os.path.basename(out))[0] + '_static_f0_mid_last.jpg'), quality=85)
