"""AI 模型贴图 → 往现役 Gem_texture 靠的「手绘平涂」贴图：只在 UV 岛内处理 → 保边平滑（去碎纹理/噪点）→ k-means 减色 → 去小斑点
→ 叠回很浅一层大尺度明暗 → 缩到 512 → 岛外按最近岛色外扩（防缩小后渗色出噪点）。
python flatten_texture.py <in_color.png> <uv_tris.json> <out.png> [--size 512] [--k 14] [--shade 0.25]"""
import json, argparse
import numpy as np, cv2
from scipy import ndimage
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('uv'); ap.add_argument('dst')
ap.add_argument('--size', type=int, default=512); ap.add_argument('--k', type=int, default=14); ap.add_argument('--shade', type=float, default=0.25); ap.add_argument('--med', type=int, default=7); ap.add_argument('--k_face', type=int, default=12)
a = ap.parse_args()
img = cv2.imdecode(np.fromfile(a.src, np.uint8), cv2.IMREAD_COLOR); H, W = img.shape[:2]
J = json.load(open(a.uv)); UV = J['tris'] if isinstance(J, dict) else J; FACE = J.get('face_tris') if isinstance(J, dict) else None
def mask_at(h, w, grow=0):
    m = np.zeros((h, w), np.uint8)
    for t in UV:
        pts = np.array([[u * w, (1 - v) * h] for u, v in t], np.float32)
        cv2.fillPoly(m, [np.round(pts * 4).astype(np.int32)], 255, lineType=cv2.LINE_8, shift=2)
    if grow: m = cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=grow)
    return m > 0
def fill_out(im, m):  # 岛外填最近岛内像素
    idx = ndimage.distance_transform_edt(~m, return_distances=False, return_indices=True)
    return im[idx[0], idx[1]]
M = mask_at(H, W, 2)
x = fill_out(img, M)
# 1) 保边平滑：mean shift + 双边，抹掉碎纹理
x = cv2.pyrMeanShiftFiltering(x, 10, 22)
x = cv2.bilateralFilter(x, 9, 40, 9)
# 2) k-means 减色（只用岛内像素）
lab = cv2.cvtColor(x, cv2.COLOR_BGR2LAB).astype(np.float32)
samp = lab[M][::7].copy()
crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 40, 0.5)
_, _, C = cv2.kmeans(samp, a.k, None, crit, 4, cv2.KMEANS_PP_CENTERS)
L = np.zeros((H, W), np.uint8)
flatlab = lab.reshape(-1, 3)
for s in range(0, flatlab.shape[0], 1 << 20):
    d = ((flatlab[s:s + (1 << 20), None, :] - C[None]) ** 2).sum(-1); L.reshape(-1)[s:s + (1 << 20)] = d.argmin(1)
# 3) 去小斑点：标签中值滤波两遍
for _ in range(2): L = cv2.medianBlur(L, a.med)
flat = C[L].astype(np.float32)
if FACE:  # 脸（头部朝前、正面投影的那些面：五官/刘海前片/眼镜）单独减色：多留几档、去斑轻一点，保住眼白/瞳孔/眼镜
    MF = np.zeros((H, W), np.uint8)
    for t in FACE:
        pts = np.array([[u * W, (1 - v) * H] for u, v in t], np.float32); cv2.fillPoly(MF, [np.round(pts * 4).astype(np.int32)], 255, shift=2)
    MF = cv2.dilate(MF, np.ones((3, 3), np.uint8), iterations=3) > 0
    _, _, CF = cv2.kmeans(lab[MF][::3].copy(), a.k_face, None, crit, 4, cv2.KMEANS_PP_CENTERS)
    LF = np.zeros((H, W), np.uint8); fl2 = lab.reshape(-1, 3)
    for s0 in range(0, fl2.shape[0], 1 << 20):
        LF.reshape(-1)[s0:s0 + (1 << 20)] = (((fl2[s0:s0 + (1 << 20), None, :] - CF[None]) ** 2).sum(-1)).argmin(1)
    LF = cv2.medianBlur(LF, 5); flat[MF] = CF[LF][MF]
    print('FACE px', int(MF.sum()))
# 4) 叠回很浅的大尺度明暗（只取亮度）
big = cv2.GaussianBlur(lab[..., 0], (0, 0), 12)
flatL = cv2.GaussianBlur(flat[..., 0], (0, 0), 12)
flat[..., 0] = np.clip(flat[..., 0] + a.shade * (big - flatL), 0, 255)
out = cv2.cvtColor(np.clip(flat, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
# 5) 缩到目标尺寸 + 外扩（岛边一圈混了岛外色，腐蚀掉再按最近岛色重填）
s = a.size; small = cv2.resize(out, (s, s), interpolation=cv2.INTER_AREA)
ms = mask_at(s, s, 0)
core = cv2.erode(ms.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=1) > 0
core = core | (ms & ~ndimage.binary_dilation(core, iterations=2))  # 太细的岛别全腐蚀掉
small = fill_out(small, core)
cv2.imencode('.png', small)[1].tofile(a.dst)
print('FLAT', a.dst, 'k', a.k, 'uv tris', len(UV), 'colors used', len(np.unique(L)))
