# 绿幕角色视频 → 透明帧序列（网页 demo 用）
# 用法：python -X utf8 key_seq.py 视频.mp4 输出目录 --start 0 --end 1.6 --n 14 [--prefix f] [--w 540 --h 960] [--muz 330,520]
# 输出：<prefix>00.webp ... + meta.js（window.SEQ={n,ext,muz}）。帧按时间均匀取样，按 9:16 铺满。
# 抠像：绿色主导度 g-max(r,b) 做软边 alpha，再把残留绿压到 max(r,b) 去溢色；银白头发边缘不会被吃掉。
import argparse, json, os, subprocess, tempfile
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument('video'); ap.add_argument('out')
ap.add_argument('--start', type=float, default=0); ap.add_argument('--end', type=float, default=None)
ap.add_argument('--n', type=int, default=14); ap.add_argument('--prefix', default='f')
ap.add_argument('--w', type=int, default=540); ap.add_argument('--h', type=int, default=960)
ap.add_argument('--t0', type=float, default=18); ap.add_argument('--t1', type=float, default=70)
ap.add_argument('--muz', default=None, help='炮口在 540x960 画面里的坐标 x,y（最后一帧）')
ap.add_argument('--feather', type=int, default=60, help='右边和上边的渐隐宽度（像素，按输出尺寸），防止缩放后露出硬边')
ap.add_argument('--reverse', action='store_true', help='倒序输出（用于蹲回）')
ap.add_argument('--meta', action='store_true', help='写 meta.js')
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a.video]).decode().strip())
end = a.end if a.end is not None else dur
ts = [a.start + (end - a.start) * i / max(1, a.n - 1) for i in range(a.n)]
if a.reverse: ts = ts[::-1]
tmp = tempfile.mkdtemp()
for i, t in enumerate(ts):
    p = os.path.join(tmp, f'{i:02d}.png')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{min(t, dur - 0.04):.3f}', '-i', a.video, '-frames:v', '1', p], check=True)
    im = np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    gd = g - np.maximum(r, b)
    alpha = np.clip(1 - (gd - a.t0) / (a.t1 - a.t0), 0, 1)
    g2 = np.minimum(g, np.maximum(r, b) + 2)          # 去溢色
    rgba = np.dstack([r, g2, b, alpha * 255]).clip(0, 255).astype(np.uint8)
    img = Image.fromarray(rgba, 'RGBA')
    # 9:16 铺满
    sw, sh = img.size; s = max(a.w / sw, a.h / sh)
    img = img.resize((round(sw * s), round(sh * s)), Image.LANCZOS)
    l = (img.width - a.w) // 2; tp = (img.height - a.h) // 2
    img = img.crop((l, tp, l + a.w, tp + a.h))
    if a.feather:
        al = np.asarray(img.split()[3]).astype(np.float32)
        ramp = np.clip(np.arange(a.w)[::-1] / a.feather, 0, 1)[None, :] * np.clip(np.arange(a.h) / a.feather, 0, 1)[:, None]
        img.putalpha(Image.fromarray((al * ramp).astype(np.uint8)))
    img.save(os.path.join(a.out, f'{a.prefix}{i:02d}.webp'), quality=88, method=5)
if a.meta:
    meta = {'n': a.n, 'ext': 'webp'}
    if a.muz: x, y = a.muz.split(','); meta['muz'] = {'x': float(x), 'y': float(y)}
    open(os.path.join(a.out, 'meta.js'), 'w', encoding='utf-8').write('window.SEQ=' + json.dumps(meta) + ';\n')
print('done', a.n, 'frames ->', a.out, 'times', [round(t, 2) for t in ts])
