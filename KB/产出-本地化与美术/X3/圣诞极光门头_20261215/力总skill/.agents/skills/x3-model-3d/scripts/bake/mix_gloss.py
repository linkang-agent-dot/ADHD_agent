# 用已烘好的漫反射 / 光泽 / 金属度重新混合（不重烘）：python mix_gloss.py <bake 目录> <前缀> <金属度贴图> <输出 png> K_METAL_DIM K_GLOSS_BASE K_GLOSS_METAL
# 公式同 bake_light.py：lit = diffuse × (1 − DIM × m) + glossy × (BASE + METAL × m)；输入 PNG 是 sRGB 8 位，先转回线性再混。
import sys

import numpy as np
from PIL import Image

D, P, MET, OUTP = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
dim, base, km = map(float, sys.argv[5:8])


def lin(path):
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.float32) / 255.0
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


diff = lin("%s/%s_lit_diffuse.png" % (D, P))
gloss = lin("%s/%s_gloss.png" % (D, P))
R = diff.shape[0]
m = np.asarray(Image.open(MET).convert("L").resize((R, R), Image.BILINEAR)).astype(np.float32)[..., None] / 255.0
# 注：bake_light.py 读金属度是 Blender 线性值（Non-Color），这里 L 通道 /255 同口径
out = np.clip(diff * (1 - dim * m) + gloss * (base + km * m), 0, 1)
srgb = np.where(out <= 0.0031308, out * 12.92, 1.055 * np.power(out, 1 / 2.4) - 0.055)
Image.fromarray((srgb * 255 + 0.5).astype(np.uint8)).save(OUTP)
print("MIXED", OUTP, dim, base, km)
