# 去右侧气泡尖角（确定性，不经 AI）：尖角所在行的右侧条带，用尖角下方一行平直右边框覆盖
# 用法: detail.py <src> <dst> R y0 y1 ref [margin]
import sys, numpy as np
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
R, y0, y1, ref = map(int, sys.argv[3:7])
m = int(sys.argv[7]) if len(sys.argv) > 7 else 22
im = np.array(Image.open(src).convert('RGBA'))
out = im.copy()
for y in range(y0, y1+1):
    out[y, R-m:] = im[ref, R-m:]
Image.fromarray(out).save(dst)
print(f'{src.split("/")[-1]}: R={R} rows {y0}-{y1} ref={ref} x0={R-m}')
