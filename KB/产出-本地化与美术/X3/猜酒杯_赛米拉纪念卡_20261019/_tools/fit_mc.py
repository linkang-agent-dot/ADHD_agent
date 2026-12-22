"""fit.py card|memory|gptcard <src> <dst_prefix>
card: muse 1280x1920 -> scale to H=2048, center-crop W=1360 -> <prefix>_1360x2048.png + _680x1024.png
gptcard: gpt 3:4 canvas with black side strips -> detect card bbox -> scale uniformly to cover 1360x2048, center-crop
memory: 1152x2048 -> <prefix>_576x1024.png
prints deformation info"""
import sys
import numpy as np
from PIL import Image
mode, src, pre = sys.argv[1:4]
im = Image.open(src).convert('RGB')
def cover(im, W, H):
    s = max(W / im.width, H / im.height)
    nw, nh = round(im.width * s), round(im.height * s)
    r = im.resize((nw, nh), Image.LANCZOS)
    x, y = (nw - W) // 2, (nh - H) // 2
    print(f'  scale {s:.4f} -> {nw}x{nh}, crop x{x} y{y} (uniform, 0% deformation)')
    return r.crop((x, y, x + W, y + H))
if mode == 'memory':
    out = im.resize((576, 1024), Image.LANCZOS) if im.size == (1152, 2048) else cover(im, 576, 1024)
    out.save(pre + '_576x1024.png'); print(pre + '_576x1024.png')
else:
    if mode == 'gptcard':
        a = np.asarray(im).astype(int).max(axis=2)
        col = np.percentile(a, 99, axis=0); row = np.percentile(a, 99, axis=1)
        xs = np.where(col >= 25)[0]; ys = np.where(row >= 25)[0]
        box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
        print('  card bbox', box, 'aspect', (box[2]-box[0])/(box[3]-box[1]), 'target', 1360/2048)
        im = im.crop(box)
    out = cover(im, 1360, 2048)
    out.save(pre + '_1360x2048.png')
    out.resize((680, 1024), Image.LANCZOS).save(pre + '_680x1024.png')
    print(pre + '_1360x2048.png')
