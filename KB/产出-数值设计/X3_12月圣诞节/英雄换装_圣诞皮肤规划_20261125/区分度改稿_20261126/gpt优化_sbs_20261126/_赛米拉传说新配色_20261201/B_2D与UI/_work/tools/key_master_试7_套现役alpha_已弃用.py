"""定稿主画(绿幕 1536x2048) → 透明主稿（定版做法）。
主画是 101706 现役立绘的同姿势重染（alpha 配准相关 0.9986），所以：
- 确定前景（离绿幕 >3px 且不偏绿）：颜色=定稿主画原像素，一位不动；
- 边带：alpha 用 101706 现役立绘的 alpha（按配准矩阵放大到主稿画布）——发丝透明度与现役一致；
  颜色：现役该处是粉发 → 直接取现役发丝色（粉发两套一样，没有绿幕污染）；否则取最近的确定前景色（新配色）。
纯色键/投影抠像试过 6 版（见 _试稿/SMW_master_rgba_试1~6），发丝橄榄绿边去不净，弃用。"""
import os, json, numpy as np, cv2
from PIL import Image
from scipy import ndimage
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace(chr(92), '/')
SRC = os.path.dirname(B) + '/候选/候选3_酒红玫瑰金.png'
im = np.array(Image.open(SRC).convert('RGB')).astype(np.float32); H, W = im.shape[:2]
AF = np.array(json.load(open(B + '/SMW/SMW_2D_qa.json', encoding='utf-8'))['F']['master_to_F_affine'], np.float32)
o = np.array(Image.open(B + '/_现役参考/Role_F_17_Skin06.png').convert('RGBA')).astype(np.float32)
op = o.copy(); op[..., :3] *= op[..., 3:4] / 255
up = cv2.warpAffine(op, AF, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
oa = np.clip(up[..., 3], 0, 255) / 255; orgb = np.clip(np.where(oa[..., None] > 0.02, up[..., :3] / np.maximum(oa[..., None], 0.02), 0), 0, 255)
bg = np.median(im[:40, :40].reshape(-1, 3), 0)
d = im[..., 1] - np.maximum(im[..., 0], im[..., 2]); dbg = bg[1] - max(bg[0], bg[2])
sure_bg = d > 0.80 * dbg
dist_bg = ndimage.distance_transform_edt(~sure_bg)
gx = lambda x: x[..., 1] - (x[..., 0] + x[..., 2]) / 2
band = ~sure_bg & ((dist_bg <= 3) | ((d > -22) & (dist_bg <= 45)) | (d > 12))
sure_fg = ~sure_bg & ~band
_, (iy, ix) = ndimage.distance_transform_edt(~sure_fg, return_indices=True)
F = im[iy, ix]
keep = band & (dist_bg > 3) & (gx(im) - gx(F) < 14)       # 金属高光/皮肤亮部：不偏绿，保持原色
band &= ~keep; sure_fg |= keep
_, (iy, ix) = ndimage.distance_transform_edt(~sure_fg, return_indices=True); F = im[iy, ix]
a = oa.copy()
a[sure_fg & (ndimage.distance_transform_edt(sure_fg) > 2)] = 1     # 前景内部一律不透明
a[sure_bg & (dist_bg == 0) & (ndimage.distance_transform_edt(sure_bg) > 6) & (oa < 0.5)] = 0
pink_o = (orgb[..., 0] > orgb[..., 1] + 35) & (orgb[..., 2] > orgb[..., 1] - 5) & (oa > 0.15)
pink_F = (F[..., 0] > F[..., 1] + 35) & (F[..., 2] > F[..., 1] - 5)
rgb = im.copy()
nf = ~sure_fg
use_o = nf & pink_o & pink_F
rgb[nf] = F[nf]; rgb[use_o] = orgb[use_o]
solid = a > 0.03
_, (jy, jx) = ndimage.distance_transform_edt(~solid, return_indices=True); rgb = rgb[jy, jx]
out = np.dstack([rgb, a * 255]).round().astype(np.uint8)
Image.fromarray(out, 'RGBA').save(B + '/SMW/SMW_master_rgba_1536x2048.png')
ys, xs = np.where(out[..., 3] > 16)
print('bbox', xs.min(), ys.min(), xs.max(), ys.max(), 'band%', round(nf[a > 0].mean() * 100, 2), 'from_orig_hair%', round(use_o[a > 0].mean() * 100, 2))
