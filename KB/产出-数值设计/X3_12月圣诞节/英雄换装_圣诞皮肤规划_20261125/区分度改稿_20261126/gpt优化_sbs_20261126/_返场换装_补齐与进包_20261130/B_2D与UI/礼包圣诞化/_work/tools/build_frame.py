"""弹窗外框 983x2430（=720:1780，零变形）。
源：gpt 细边框稿（1360x2048，内外品红/浅底）。做法：
1) 抠图：内部品红按「品红度」软抠；外圈四角浅底从角点洪泛抠掉；半透明边颜色取最近不透明像素（去品红溢色）。
2) 等比缩到宽 983（四角、顶/底中饰不变形）。
3) 高度不够的部分：用自相关量出左右边带花纹的重复周期 P，在边带中段整周期复制插入（不拉伸）；
   不足一个周期的余数，只在插入段内部做 <1% 的纵向重采样。
python build_frame.py RAW.png OUT.png
"""
import sys, json
import numpy as np, cv2
from PIL import Image
from scipy import ndimage

src, out = sys.argv[1], sys.argv[2]
TW, TH = 983, 2430
a = np.array(Image.open(src).convert('RGB')).astype(np.float32)
h, w = a.shape[:2]
r, g, b = a[..., 0], a[..., 1], a[..., 2]
mag = np.minimum(r, b) - g                     # 品红度
inner = mag > 110
lab, n = ndimage.label(inner); sizes = ndimage.sum(inner, lab, range(1, n + 1))
inner = lab == (1 + int(np.argmax(sizes)))     # 最大连通品红区 = 内部
inner_zone = ndimage.binary_dilation(inner, iterations=4)
alpha = np.ones((h, w), np.float32)
soft = np.clip((150 - mag) / 90, 0, 1)
alpha[inner_zone] = soft[inner_zone]
alpha[inner] = 0
# 外圈四角浅底
u8 = a.astype(np.uint8).copy(); outside = np.zeros((h + 2, w + 2), np.uint8)
for (x, y) in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
    cv2.floodFill(u8, outside, (x, y), (0, 0, 0), (28, 28, 28), (28, 28, 28), cv2.FLOODFILL_MASK_ONLY | (255 << 8) | 8)
outside = outside[1:-1, 1:-1] > 0
alpha[outside] = 0
alpha[ndimage.binary_dilation(outside, iterations=1) & ~outside] *= 0.5
# 去溢色
solid = alpha >= 0.98
_, (iy, ix) = ndimage.distance_transform_edt(~solid, return_indices=True)
semi = (alpha > 0) & ~solid
a[semi] = a[iy[semi], ix[semi]]
a[alpha == 0] = 0
rgba = np.dstack([a, alpha * 255]).astype(np.uint8)
# 内口实测（源像素）
ys, xs = np.where(inner)
ins_src = {'left': int(xs.min()), 'right': int(w - 1 - xs.max()), 'top': int(ys.min()), 'bottom': int(h - 1 - ys.max())}
# 等比缩到宽 983
s = TW / w; sh = round(h * s)
im = np.array(Image.fromarray(rgba, 'RGBA').resize((TW, sh), Image.LANCZOS)).astype(np.float32)
need = TH - sh
# 左右边带周期：纵向自相关（两侧取均值），只在 60..420 内找，取最强峰
y0, y1 = int(sh * 0.22), int(sh * 0.78)
band_w = max(8, int(ins_src['left'] * s) - 2)
def corr(prof, p): return (prof[:-p] * prof[p:]).sum() / np.sqrt((prof[:-p] ** 2).sum() * (prof[p:] ** 2).sum())
pl = im[y0:y1, 2:band_w, :3].mean(2).mean(1); pr = im[y0:y1, TW - band_w:TW - 2, :3].mean(2).mean(1)
pl -= pl.mean(); pr -= pr.mean()
cands = [(corr(pl, q) + corr(pr, q)) / 2 for q in range(60, 420)]
P = 60 + int(np.argmax(cands)); best = max(cands)
# 插入整周期：取 ceil(need/P) 个，多出来的 extra 由整个边带中段（y0..y1+插入）统一纵向压缩吸收
k = -(-need // P); extra = k * P - need
yc = sh // 2
seg = im[yc - P:yc]
mid = np.concatenate([im[y0:yc]] + [seg] * k + [im[yc:y1]], 0)
mid_len = mid.shape[0] - extra
mid = np.array(Image.fromarray(np.clip(mid, 0, 255).astype(np.uint8), 'RGBA').resize((TW, mid_len), Image.LANCZOS)).astype(np.float32)
res = np.concatenate([im[:y0], mid, im[y1:]], 0)
rem = extra
assert res.shape[:2] == (TH, TW), res.shape
Image.fromarray(np.clip(res, 0, 255).astype(np.uint8), 'RGBA').save(out)
al = res[..., 3]; ys, xs = np.where(al < 10)
mid = al[TH // 2]; xin = np.where(mid < 10)[0]; col = al[:, TW // 2 + 40]; yin = np.where(col < 10)[0]
info = {'src_size': [w, h], 'uniform_scale': round(s, 4), 'scaled_height': sh, 'period_px': int(P), 'period_corr': round(float(best), 3),
        'inserted_px': int(need), 'whole_periods': int(k), 'remainder_px': int(rem),
        'band_mid_compress_pct': round(extra / (mid_len + extra) * 100, 2), 'band_mid_rows': [y0, y1],
        'inner_opening_983': {'left': int(xin.min()), 'right': int(TW - 1 - xin[xin > TW // 2].max()) if (xin > TW // 2).any() else None,
                              'top': int(yin.min()), 'bottom': int(TH - 1 - yin.max())},
        'inner_opening_720': None}
io = info['inner_opening_983']; k720 = 720 / TW
info['inner_opening_720'] = {k2: round(v * k720, 1) for k2, v in io.items() if v is not None}
print(json.dumps(info, ensure_ascii=False))
json.dump(info, open(out[:-4] + '_build.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
