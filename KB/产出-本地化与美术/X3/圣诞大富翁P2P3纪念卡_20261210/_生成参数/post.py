# -*- coding: utf-8 -*-
"""卡面后处理：muse 原生 2:3 等比放大 + 居中裁；gpt 3:4 黑边画布按黑边取卡框再等比放大 + 居中裁。输出 1360x2048 RGB。
用法: python post.py <src> <dst>
打印: 模式、源尺寸、裁切、横向形变(%)"""
import sys
import numpy as np
from PIL import Image

src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGB')
W, H = im.size
mode = 'native'
if abs(W / H - 2 / 3) > 0.01:
    mode = 'blackbar'
    a = np.asarray(im.convert('L')).astype(np.float32)
    colp = np.percentile(a, 99, axis=0)
    cols = np.where(colp >= 25)[0]
    rowp = np.percentile(a, 99, axis=1)
    rows = np.where(rowp >= 25)[0]
    im = im.crop((int(cols[0]), int(rows[0]), int(cols[-1]) + 1, int(rows[-1]) + 1))
w, h = im.size
ar = w / h
target = 1360 / 2048
# 等比缩放到覆盖 1360x2048，再居中裁，不做非等比拉伸
s = max(1360 / w, 2048 / h)
nw, nh = round(w * s), round(h * s)
if max(nw - 1360, nh - 2048) > 24:  # 裁太多会切掉金框 → 改为直接缩放，记录形变
    im.resize((1360, 2048), Image.LANCZOS).save(dst)
    print(f'{mode} src={W}x{H} card={w}x{h} STRETCH 横向形变={(target / ar - 1) * 100:+.1f}%')
    sys.exit(0)
im2 = im.resize((nw, nh), Image.LANCZOS)
l, t = (nw - 1360) // 2, (nh - 2048) // 2
im2.crop((l, t, l + 1360, t + 2048)).save(dst)
print(f'{mode} src={W}x{H} card={w}x{h} ratio_dev={(ar / target - 1) * 100:+.1f}% crop_lr={nw - 1360}px crop_tb={nh - 2048}px')
