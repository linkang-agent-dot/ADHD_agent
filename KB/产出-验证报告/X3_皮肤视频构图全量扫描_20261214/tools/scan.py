"""Scan all SBS hero-skin entrance videos + club idle videos: union alpha bbox over ~1fps frames."""
import subprocess, os, sys, json, tempfile, glob
import numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor

root = 'E:/X3Worktrees/skin-reframe-20261214/client/Assets/Res/Video'
files = sorted(glob.glob(root + '/VideoRes/HeroSkin/*_sbs.mp4')) + sorted(glob.glob(root + '/HeroClubVideo/*_idle_sbs.mp4'))

def one(p):
    try:
        tmp = tempfile.mkdtemp()
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', p, '-vf', 'fps=2', os.path.join(tmp, 'f%03d.png')], check=True, timeout=120)
        fs = sorted(os.listdir(tmp))
        im0 = Image.open(os.path.join(tmp, fs[0]))
        W, H = im0.size
        x0 = y0 = 10**9; x1 = y1 = -1
        fh = []
        for f in fs:
            a = np.array(Image.open(os.path.join(tmp, f)).convert('L'))
            a = a[:, W // 2:] if W >= H else a[H // 2:, :]
            m = a > 40
            ys, xs = np.where(m)
            if len(xs) == 0: continue
            fh.append((ys.max() - ys.min() + 1)); x0 = min(x0, xs.min()); x1 = max(x1, xs.max()); y0 = min(y0, ys.min()); y1 = max(y1, ys.max())
        hh, ww = (H, W // 2) if W >= H else (H // 2, W)
        return dict(file=p.replace(root + '/', ''), W=W, H=H, top=round(y0 / hh, 3), bot=round((y1 + 1) / hh, 3),
                    h=round((y1 - y0 + 1) / hh, 3), cx=round((x0 + x1) / 2 / ww, 3), w=round((x1 - x0 + 1) / ww, 3),
                    left=round(x0 / ww, 3), fh_med=round(float(np.median(fh)) / hh, 3), fh_min=round(min(fh) / hh, 3), right=round((x1 + 1) / ww, 3))
    except Exception as e:
        return dict(file=p.replace(root + '/', ''), err=str(e)[:100])

with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(one, files))
json.dump(res, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(res))
