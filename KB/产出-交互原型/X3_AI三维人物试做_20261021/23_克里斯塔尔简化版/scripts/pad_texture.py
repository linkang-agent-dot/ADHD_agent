"""贴图岛外按最近岛内颜色外扩（整张填满），烘焙/缩小时就不会采到岛外黑底。python pad_texture.py <in.png> <uv_tris.json> <out.png>"""
import sys, json, numpy as np, cv2
from scipy import ndimage
src, uvp, dst = sys.argv[1:4]
img = cv2.imdecode(np.fromfile(src, np.uint8), cv2.IMREAD_COLOR); H, W = img.shape[:2]
J = json.load(open(uvp)); UV = J['tris'] if isinstance(J, dict) else J
m = np.zeros((H, W), np.uint8)
for t in UV:
    pts = np.array([[u * W, (1 - v) * H] for u, v in t], np.float32); cv2.fillPoly(m, [np.round(pts * 4).astype(np.int32)], 255, shift=2)
m = cv2.erode(m, np.ones((3, 3), np.uint8), iterations=1) > 0   # 岛边 1px 常混黑底，一起重填
idx = ndimage.distance_transform_edt(~m, return_distances=False, return_indices=True)
cv2.imencode('.png', img[idx[0], idx[1]])[1].tofile(dst); print('PAD', dst)
