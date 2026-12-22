# 黑金古王座 → 永冬王座：贴图/图标确定性改色（与黑五「搬 P2 王座、贴图改黑金」同法；模型网格复用）
# 金色(色相 20~60°)→霜银带冰蓝；红宝石(色相<15°或>335°)→蓝宝石；黑漆→深午夜蓝；alpha 不动。
import sys, numpy as np
from PIL import Image
def recolor(src, dst):
    im = Image.open(src).convert("RGBA"); a = np.asarray(im).astype(np.float32) / 255
    rgb = a[..., :3]; al = a[..., 3:]
    hsv = np.asarray(Image.fromarray((rgb * 255).astype(np.uint8)).convert("HSV")).astype(np.float32) / 255
    h, s, v = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
    gold = (h >= 18) & (h <= 62) & (s > 0.18)
    red = ((h < 15) | (h > 335)) & (s > 0.35)
    dark = v < 0.22
    h2, s2, v2 = h.copy(), s.copy(), v.copy()
    h2[gold] = 208; s2[gold] = np.clip(s[gold] * 0.55, 0, 1); v2[gold] = np.clip(v[gold] * 0.88, 0, 1)
    h2[red] = 222; s2[red] = np.clip(s[red] * 0.95, 0, 1); v2[red] = np.clip(v[red] * 1.05, 0, 1)
    nd = dark & ~gold & ~red
    h2[nd] = 220; s2[nd] = np.maximum(s[nd], 0.35)
    out = Image.merge("HSV", [Image.fromarray((h2 / 360 * 255).astype(np.uint8)), Image.fromarray((s2 * 255).astype(np.uint8)), Image.fromarray((v2 * 255).astype(np.uint8))]).convert("RGB")
    o = np.dstack([np.asarray(out), (al[..., 0] * 255).astype(np.uint8)])
    Image.fromarray(o, "RGBA").save(dst)
if __name__ == "__main__":
    recolor(sys.argv[1], sys.argv[2])
