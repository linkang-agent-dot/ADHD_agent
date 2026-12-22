"""在给定 UV 三角形范围内，把「接近白色」的像素改涂成指定颜色（默认取贴图里裙子主色压暗 15%）。只动白色，皮肤/蓝色不动。
python paint_uv_region.py <in.png> <tris.json> <out.png> [--ref_uv u,v] [--dark 0.85] [--white 185]"""
import json, argparse, numpy as np, cv2
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('tris'); ap.add_argument('dst')
ap.add_argument('--color', default=''); ap.add_argument('--dark', type=float, default=0.85); ap.add_argument('--white', type=int, default=185)
a = ap.parse_args()
img = cv2.imdecode(np.fromfile(a.src, np.uint8), cv2.IMREAD_COLOR); H, W = img.shape[:2]
m = np.zeros((H, W), np.uint8)
for t in json.load(open(a.tris)):
    pts = np.array([[u * W, (1 - v) * H] for u, v in t], np.float32); cv2.fillPoly(m, [np.round(pts * 4).astype(np.int32)], 255, shift=2)
m = cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=2) > 0
white = img.min(-1) > a.white
if a.color: col = np.array([int(a.color[i:i + 2], 16) for i in (4, 2, 0)], np.float32)
else:
    blue = (img[..., 0].astype(int) - img[..., 2] > 60)  # BGR: 蓝 >> 红 = 裙子主色
    col = np.median(img[blue], 0)
col = np.clip(col * a.dark, 0, 255).astype(np.uint8)
sel = m & white; img[sel] = col
cv2.imencode('.png', img)[1].tofile(a.dst); print('PAINT px', int(sel.sum()), 'color(BGR)', col.tolist())
