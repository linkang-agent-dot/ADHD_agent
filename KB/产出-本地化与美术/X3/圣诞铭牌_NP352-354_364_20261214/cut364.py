# 364 绿幕原图 -> 透明 self 源图（确定性抠图：外缘连通强绿 + 封闭绿口袋>300px，软边+去溢色），缩到 256 宽量级
import sys, numpy as np
from PIL import Image
from scipy import ndimage
raw, out = sys.argv[1], sys.argv[2]
im = np.asarray(Image.open(raw).convert('RGB')).astype(np.float32)
r, g, b = im[..., 0], im[..., 1], im[..., 2]
gr = g - np.maximum(r, b)
strong = gr > 60
lab, n = ndimage.label(strong)
border = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
sz = ndimage.sum(strong, lab, range(1, n + 1))
pocket = [i + 1 for i, v in enumerate(sz) if v > 300]
bg = np.isin(lab, list(border[border > 0]) + pocket)
near = ndimage.binary_dilation(bg, iterations=3) & ~bg
alpha = np.ones(gr.shape, np.float32); alpha[bg] = 0
soft = np.clip(1 - (gr - 10) / 50.0, 0, 1); alpha[near] = soft[near]
band = ndimage.binary_dilation(bg, iterations=6) & ~bg
g2 = np.where(band, np.minimum(g, np.maximum(r, b)), g)
o = Image.fromarray(np.dstack([r, g2, b, alpha * 255]).clip(0, 255).astype(np.uint8), 'RGBA')
a = o.getchannel('A').point(lambda v: 255 if v > 20 else 0)
o = o.crop(a.getbbox())
# 现役 elysia 小图标内容宽约 230/256；缩到宽 240 方便与同批对齐（build 工具会再按高 175 等比缩）
o = o.resize((240, round(o.height * 240 / o.width)), Image.LANCZOS)
o.save(out); print(out, o.size)
