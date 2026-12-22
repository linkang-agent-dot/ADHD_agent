# -*- coding: utf-8 -*-
"""黑五集卡册：绿幕多物件拼板 -> 逐件透明卡面 256x256。
流程: grfal remove_background(整板) -> 连通域按格子归属 -> 每件裁 bbox -> 等比缩进 224x224 框、居中贴 256x256
      （照现役 img_card_v2_*：主体长边 224、四周 16px 透明边）-> despill_alpha -> verify_transparency
用法: python post_cards.py <raw.png> <out_dir> <rows> <cols> <name1,name2,...>   (名字按 左->右、上->下)
      加 --size 512 --box 470 可出册封面 512 规格（现役 grand_collector 主体高 469）。
"""
import sys, os, subprocess, argparse
import numpy as np
from PIL import Image
from scipy import ndimage
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'C:\ADHD_agent\KB\产出-本地化与美术\X3\黑五大富翁包装_20261019\_生成脚本')
from post import remove_bg  # noqa: E402  复用大富翁包装 post.py 的 grfal 抠图
S = r'C:\Users\linkang\.claude\skills\x3-media\scripts' + '\\'

ap = argparse.ArgumentParser()
ap.add_argument('raw'); ap.add_argument('out_dir'); ap.add_argument('rows', type=int); ap.add_argument('cols', type=int)
ap.add_argument('names'); ap.add_argument('--size', type=int, default=256); ap.add_argument('--box', type=int, default=224)
a = ap.parse_args()
names = a.names.split(',')
os.makedirs(a.out_dir, exist_ok=True)
cut = os.path.join(a.out_dir, '_cut_' + os.path.basename(a.raw))
if not os.path.exists(cut):
    remove_bg(a.raw, cut)
im = Image.open(cut).convert('RGBA')
A = np.array(im)[:, :, 3]
H, W = A.shape
lab, n = ndimage.label(A > 16)
sizes = ndimage.sum(np.ones_like(A), lab, range(1, n + 1))
cells = {}
for i, sz in enumerate(sizes, 1):
    if sz < 0.0005 * H * W:  # 碎屑（小火花/尘点）按最近格子归属，太小的直接丢
        if sz < 40:
            continue
    ys, xs = np.nonzero(lab == i)
    r = min(int(ys.mean() / H * a.rows), a.rows - 1); c = min(int(xs.mean() / W * a.cols), a.cols - 1)
    cells.setdefault(r * a.cols + c, []).append(i)
for idx, name in enumerate(names):
    comps = cells.get(idx, [])
    if not comps:
        print('MISSING cell', idx, name); continue
    mask = np.isin(lab, comps)
    ys, xs = np.nonzero(mask)
    box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    arr = np.array(im).copy(); arr[:, :, 3] = np.where(mask, arr[:, :, 3], 0)
    piece = Image.fromarray(arr).crop(box)
    s = a.box / max(piece.size)
    piece = piece.resize((max(1, round(piece.width * s)), max(1, round(piece.height * s))), Image.LANCZOS)
    canvas = Image.new('RGBA', (a.size, a.size), (0, 0, 0, 0))
    canvas.paste(piece, ((a.size - piece.width) // 2, (a.size - piece.height) // 2), piece)
    out = os.path.join(a.out_dir, name + '.png')
    tmp = out[:-4] + '_nodespill.png'
    canvas.save(tmp)
    subprocess.run([sys.executable, S + 'despill_alpha.py', '--in', tmp, '--out', out], capture_output=True)
    os.remove(tmp)
    r = subprocess.run([sys.executable, S + 'verify_transparency.py', out], capture_output=True)
    print(name, piece.size, 'verify exit', r.returncode, r.stdout.decode('utf-8', 'replace').strip().splitlines()[-1:] )
