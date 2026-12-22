"""Reframe SBS videos (left=color, right=alpha): scale + translate both halves identically.

usage: reframe.py MODE in.mp4 out.mp4
  MODE entrance: figure union-bbox -> height 0.90, bottom 0.95, centered x  (match violet_skin02_sbs)
  MODE club:     figure bottom -> 0.93 (match RoleF1028_0 default), top >= 0.025, keep center x
"""
import subprocess, sys, json, os, tempfile
import numpy as np
from PIL import Image

mode, outdir = sys.argv[1:3]
srcs = sys.argv[3:]
os.makedirs(outdir, exist_ok=True)

def probe(p):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                        'stream=width,height,r_frame_rate', '-of', 'json', p], capture_output=True, text=True).stdout
    s = json.loads(o)['streams'][0]
    return s['width'], s['height'], s['r_frame_rate']

W, H, fps = probe(srcs[0])
hw = W // 2
x0 = y0 = 10**9; x1 = y1 = -1
for src in srcs:
  tmp = tempfile.mkdtemp()
  subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', src, '-vf', f"select='not(mod(n\\,3))',crop={hw}:{H}:{hw}:0",
                '-vsync', 'vfr', os.path.join(tmp, 'a%04d.png')], check=True)
  for f in os.listdir(tmp):
    a = np.array(Image.open(os.path.join(tmp, f)).convert('L')) > 40
    ys, xs = np.where(a)
    if len(xs) == 0: continue
    x0 = min(x0, xs.min()); x1 = max(x1, xs.max()); y0 = min(y0, ys.min()); y1 = max(y1, ys.max())
bw, bh = x1 - x0 + 1, y1 - y0 + 1
cx = (x0 + x1) / 2
if mode == 'entrance':
    s = min(0.955 * H / bh, 0.96 * hw / bw)
    tcx = hw / 2
    if os.environ.get('HEIGHT_ONLY'):
        s = 0.955 * H / bh
        tcx = 0.98 * hw - bw * s / 2  # keep right edge in frame, let left prop tip clip
    tbot = 0.97 * H
else:
    tbot = 0.93 * H
    s = min(1.0, (tbot - 0.025 * H) / bh)
    tcx = cx
# new canvas offset: scaled pixel (x*s) should land at x*s - ox
ox = cx * s - tcx
oy = (y1 + 1) * s - tbot
SW, SH = round(hw * s), round(H * s)
P = 2000
cropx, cropy = round(ox) + P, round(oy) + P
print(f'{len(srcs)} files union=({x0},{y0},{x1},{y1}) h={bh/H:.3f} -> s={s:.3f} newtop={(y0*s-oy)/H:.3f} newbot={((y1+1)*s-oy)/H:.3f} newx=({(x0*s-ox):.0f},{(x1*s-ox):.0f})/{hw}')
half = f"scale={SW}:{SH}:flags=lanczos,pad={SW+2*P}:{SH+2*P}:{P}:{P}:black,crop={hw}:{H}:{cropx}:{cropy}"
fc = f"[0:v]crop={hw}:{H}:0:0,{half}[c];[0:v]crop={hw}:{H}:{hw}:0,{half}[a];[c][a]hstack=2,format=yuv420p[v]"
for src in srcs:
    _, _, f2 = probe(src)
    dst = os.path.join(outdir, os.path.basename(src))
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', src, '-filter_complex', fc, '-map', '[v]', '-map', '0:a?', '-c:a', 'copy',
                    '-c:v', 'libx264', '-profile:v', 'high', '-crf', '18', '-preset', 'slow', '-r', f2,
                    '-movflags', '+faststart', dst], check=True)
    print('  ->', dst)
