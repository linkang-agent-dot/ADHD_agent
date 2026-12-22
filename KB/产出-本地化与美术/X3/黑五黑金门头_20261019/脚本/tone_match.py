"""Blender 渲染 → Unity 观感的固定调色曲线（逐通道分位数映射）。
fit: python tone_match.py fit <blender渲染.png> <unity渲染.png> <lut.npy>   （同一套门头、同机位，只取不透明像素）
apply: python tone_match.py apply <lut.npy> <in.png> <out.png>
标定对：万圣 Skin13，Unity 图标渲染 door13_y28.png vs Blender(DOOR_EMIS=1.0 DOOR_SUN=3.0 DOOR_AMB=1.0)。
"""
import sys, numpy as np
from PIL import Image
def px(p):
    a = np.array(Image.open(p).convert('RGBA')).astype(np.float32) / 255
    return a, a[..., 3] > 0.9
if sys.argv[1] == 'fit':
    (b, mb), (u, mu) = px(sys.argv[2]), px(sys.argv[3])
    q = np.linspace(0, 100, 257)
    lut = np.zeros((3, 256), np.float32)
    for c in range(3):
        xb = np.percentile(b[..., c][mb], q); yu = np.percentile(u[..., c][mu], q)
        xb = np.maximum.accumulate(xb + np.arange(len(xb)) * 1e-6)
        lut[c] = np.clip(np.interp(np.arange(256) / 255, xb, yu), 0, 1)
    np.save(sys.argv[4], lut); print('saved', sys.argv[4])
else:
    lut = np.load(sys.argv[2]); a, _ = px(sys.argv[3])
    idx = (a[..., :3] * 255).round().astype(int)
    for c in range(3): a[..., c] = lut[c][idx[..., c]]
    Image.fromarray((a * 255).round().astype(np.uint8), 'RGBA').save(sys.argv[4]); print('saved', sys.argv[4])
