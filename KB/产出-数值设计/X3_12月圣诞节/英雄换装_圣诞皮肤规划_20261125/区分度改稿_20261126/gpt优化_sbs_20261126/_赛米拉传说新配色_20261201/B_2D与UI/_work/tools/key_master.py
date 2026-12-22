"""定稿主画(绿幕 1536x2048) → 透明主稿 v2。
边带内做「投影抠像」：未知像素 C = a*F + (1-a)*BG，F 取最近的确定前景色，a 由 (C-F) 在 (BG-F) 上的投影求出，
再反解真实前景色并去绿溢。确定前景（离绿幕远、不偏绿）的像素颜色一位不动。"""
import os, numpy as np
from PIL import Image
from scipy import ndimage
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace(chr(92), '/')
SRC = os.path.dirname(B) + '/候选/候选3_酒红玫瑰金.png'
im = np.array(Image.open(SRC).convert('RGB')).astype(np.float32)
bg = np.median(im[:40, :40].reshape(-1, 3), 0)
d = im[..., 1] - np.maximum(im[..., 0], im[..., 2]); dbg = bg[1] - max(bg[0], bg[2])
sure_bg = d > 0.80 * dbg
# 主体连通域外的一律算背景
subj = ~sure_bg; lab, n = ndimage.label(subj); sz = ndimage.sum(subj, lab, range(1, n + 1))
subj = np.isin(lab, [i + 1 for i, s in enumerate(sz) if s > 400]); sure_bg = ~subj | sure_bg
dist_bg = ndimage.distance_transform_edt(~sure_bg)
unknown = ~sure_bg & ((dist_bg <= 3) | ((d > -22) & (dist_bg <= 45)) | (d > 12))
sure_fg = ~sure_bg & ~unknown
_, (iy, ix) = ndimage.distance_transform_edt(~sure_fg, return_indices=True)
F = ndimage.uniform_filter(np.where(sure_fg[..., None], im, 0), (5, 5, 1)) / np.maximum(ndimage.uniform_filter(sure_fg.astype(np.float32), 5), 1e-3)[..., None]
F = np.where(sure_fg[..., None], F, 0); F = F[iy, ix]          # 最近确定前景的局部均色
v = bg - F; proj = ((im - F) * v).sum(2) / np.maximum((v * v).sum(2), 1)
a = np.ones(im.shape[:2], np.float32); a[sure_bg] = 0
a[unknown] = np.clip(1 - proj[unknown], 0, 1)
a[unknown & (a < 0.06)] = 0; a[unknown & (a > 0.94)] = 1
# 护栏：离绿幕 >3px 且并不比邻近前景更偏绿的像素（金属高光、皮肤亮部）一律保持不透明、颜色不动
gx = lambda x: x[..., 1] - (x[..., 0] + x[..., 2]) / 2
keep = unknown & (dist_bg > 3) & ((gx(im) - gx(F) < 14) | (gx(im) < 8))   # 第二条：本身不偏绿的暗部/灰白（指缝阴影）不许抠穿
a[keep] = 1; unknown = unknown & ~keep
a = np.where(unknown, ndimage.median_filter(a, 3), a)
af = a[..., None]
rec = np.clip((im - (1 - af) * bg) / np.maximum(af, 1e-3), 0, 255)
lumF = F.mean(2, keepdims=True); lumR = rec.mean(2, keepdims=True); lumC = im.mean(2, keepdims=True)
cap = np.maximum(lumF * 1.15, np.where(af > 0.9, lumC, 0))          # 反解色不许比邻近前景亮太多（防白点边）
rec = rec * np.minimum(1, cap / np.maximum(lumR, 1))
lumR = rec.mean(2, keepdims=True); floor = np.minimum(lumF, lumC) * 0.85
rec = np.clip(rec * np.maximum(1, floor / np.maximum(lumR, 1)), 0, 255)   # 也不许比邻近前景暗太多（防黑点）
rgb = np.where(unknown[..., None], np.where(af > 0.35, rec, F), im)
# 去绿溢（只在未知带）
lim = np.maximum(rgb[..., 0], rgb[..., 2]); g = rgb[..., 1]
rgb[..., 1] = np.where(unknown & (g > lim), lim, g)
# 未知带里仍残留的黄绿（R≈G>B 且非金属高光）往 F 的色相拉
resid = unknown & (rgb[..., 1] > rgb[..., 2] + 4) & (rgb[..., 1] > rgb[..., 0] - 45) & (F[..., 0] > F[..., 1] + 30)
rgb[resid] = F[resid] * (rgb[resid].mean(1, keepdims=True) / np.maximum(F[resid].mean(1, keepdims=True), 1)).clip(0.6, 1.3)
rgb = np.clip(rgb, 0, 255)
solid = a > 0.05
_, (jy, jx) = ndimage.distance_transform_edt(~solid, return_indices=True); rgb = rgb[jy, jx]
out = np.dstack([rgb, a * 255]).round().astype(np.uint8)
Image.fromarray(out, 'RGBA').save(B + '/SMW/SMW_master_rgba_1536x2048.png')
ys, xs = np.where(out[..., 3] > 16)
print('bg', bg, 'bbox', xs.min(), ys.min(), xs.max(), ys.max(), 'unknown%', round(unknown.mean() * 100, 2), 'semi%', round(((a > 0) & (a < 1)).mean() * 100, 2), 'resid px', int(resid.sum()))
