# gptsq.py <src> <dst_prefix> : gpt 3:4 black-strip canvas -> card bbox -> resize to 1360x2048 (keeps whole frame), prints deformation
import sys
import numpy as np
from PIL import Image
src, pre = sys.argv[1:3]
im = Image.open(src).convert('RGB')
a = np.asarray(im).astype(int).max(axis=2)
col = np.percentile(a, 99, axis=0); row = np.percentile(a, 99, axis=1)
xs = np.where(col >= 25)[0]; ys = np.where(row >= 25)[0]
box = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
c = im.crop(box); o = c.resize((1360, 2048), Image.LANCZOS)
o.save(pre + '_1360x2048.png'); o.resize((680, 1024), Image.LANCZOS).save(pre + '_680x1024.png')
dx = 1360 / c.width; dy = 2048 / c.height
print(pre, 'bbox', box, 'aspect deform %+.1f%%' % ((dx / dy - 1) * 100))
