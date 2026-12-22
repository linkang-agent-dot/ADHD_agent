"""透明主稿 → 立绘 1024x1536 / 英雄卡 308x420 / 头像 256x256，逐张对齐 104006 现役同名件。
F：主稿 alpha 与现役立绘 alpha 做 ECC 仿射配准（主稿是原皮的同姿势重染，像素级对应）。
C/H：SIFT 求「现役立绘 → 现役卡/头像」的相似变换，与 F 的变换复合后直接从 1536x2048 主稿采样（不二次缩放）；
     alpha 用现役卡/头像的 alpha（剪裁、圆弧渐隐 100% 同现役），半透明边 RGB 取最近不透明色。"""
import os, json, numpy as np, cv2
from PIL import Image
from scipy import ndimage
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace(chr(92), '/')
REF = B + '/_现役参考'; OUT = B + '/ELB'
M = np.array(Image.open(OUT + '/ELB_master_rgba_1536x2048.png'))
# 预乘采样，防边缘渗色
Mp = M.astype(np.float32); Mp[..., :3] *= Mp[..., 3:4] / 255
def load(n): return np.array(Image.open(f'{REF}/{n}').convert('RGBA'))
oF, oC, oH = load('Role_F_40_Skin06.png'), load('Role_C_40_Skin06.png'), load('Img_C_H_40_Skin06.png')

def warp(A, size):  # A: 2x3 master->dst
    w, h = size
    o = cv2.warpAffine(Mp, A, (w, h), flags=cv2.INTER_AREA if abs(A[0, 0]) < 0.6 else cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    return o
def warp_area(A, size, ss=4):
    """超采样后面积平均，缩小时更干净"""
    w, h = size; S = np.diag([ss, ss, 1.0]) @ np.vstack([A, [0, 0, 1]])
    big = cv2.warpAffine(Mp, S[:2].astype(np.float32), (w * ss, h * ss), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    big = np.clip(big, 0, 255)
    o = big.reshape(h, ss, w, ss, 4).mean((1, 3))
    return o
def unpremul(o):
    a = o[..., 3:4]; rgb = np.where(a > 0.5, o[..., :3] * 255 / np.maximum(a, 0.5), 0)
    return np.clip(rgb, 0, 255), a[..., 0]

# ---- F
ys, xs = np.where(M[..., 3] > 16); mb = (xs.min(), ys.min(), xs.max(), ys.max())
ys, xs = np.where(oF[..., 3] > 16); ob = (xs.min(), ys.min(), xs.max(), ys.max())
s = (ob[3] - ob[1]) / (mb[3] - mb[1])
A0 = np.array([[s, 0, ob[0] - mb[0] * s], [0, s, ob[1] - mb[1] * s]], np.float32)
init = warp_area(A0, (1024, 1536))
ga = cv2.GaussianBlur(oF[..., 3].astype(np.float32) / 255, (0, 0), 2); gb = cv2.GaussianBlur(init[..., 3] / 255, (0, 0), 2)
W = np.eye(2, 3, dtype=np.float32)
cc, W = cv2.findTransformECC(ga, gb.astype(np.float32), W, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-7), None, 5)
# W: dst(orig) coords -> init coords ; master->orig = inv(W) @ A0
Wi = np.linalg.inv(np.vstack([W, [0, 0, 1]])); AF = (Wi @ np.vstack([A0, [0, 0, 1]]))[:2]
print('ECC cc', cc, 'AF', np.round(AF, 4).tolist())
f = warp_area(AF.astype(np.float32), (1024, 1536)); rgb, a = unpremul(f)
a = np.where(a < 3, 0, a); rgb[a == 0] = 0
Fout = np.dstack([rgb, a]).round().astype(np.uint8)
Image.fromarray(Fout, 'RGBA').save(OUT + '/ELB_Role_F_1024x1536.png')
ao = oF[..., 3] > 127; an = Fout[..., 3] > 127
ys, xs = np.where(Fout[..., 3] > 16); nb = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
qa = {'F': {'ecc_cc': round(float(cc), 4), 'alpha_iou_vs_104006': round(float((ao & an).sum() / (ao | an).sum()), 4),
            'bbox_new': nb, 'bbox_104006': [int(v) for v in ob], 'master_to_F_affine': np.round(AF, 5).tolist()}}

# ---- C / H
sift = cv2.SIFT_create(6000)
def sim(src_rgba, dst_rgba):
    def gray(x):
        bg = np.full(x.shape[:2], 128, np.float32); a = x[..., 3:4].astype(np.float32) / 255
        g = cv2.cvtColor(x[..., :3], cv2.COLOR_RGB2GRAY).astype(np.float32)
        return (g * a[..., 0] + bg * (1 - a[..., 0])).astype(np.uint8)
    k1, d1 = sift.detectAndCompute(gray(src_rgba), None)
    up = cv2.resize(dst_rgba, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
    k2, d2 = sift.detectAndCompute(gray(up), None)
    m = cv2.BFMatcher().knnMatch(d1, d2, k=2); good = [p for p, q in m if p.distance < 0.75 * q.distance]
    P1 = np.float32([k1[g.queryIdx].pt for g in good]); P2 = np.float32([k2[g.trainIdx].pt for g in good]) / 3
    T, inl = cv2.estimateAffinePartial2D(P1, P2, method=cv2.RANSAC, ransacReprojThreshold=1.5)
    return T, int(inl.sum()), len(good)
for kind, o, name in (('C', oC, 'Role_C'), ('H', oH, 'Img_C_H')):
    T, ninl, ng = sim(oF, o)
    sc = float(np.hypot(T[0, 0], T[1, 0])); rot = float(np.degrees(np.arctan2(T[1, 0], T[0, 0])))
    A = (np.vstack([T, [0, 0, 1]]) @ np.vstack([AF, [0, 0, 1]]))[:2].astype(np.float32)
    h, w = o.shape[:2]
    x = warp_area(A, (w, h)); rgb, an_ = unpremul(x)
    alpha = o[..., 3].copy()
    # 现役 alpha 内、新稿没画到的像素：取最近的新稿不透明像素色
    solid = an_ > 200
    _, (iy, ix) = ndimage.distance_transform_edt(~solid, return_indices=True)
    need = ~solid
    miss = float(((alpha > 127) & (an_ < 64)).sum() / max(1, (alpha > 127).sum()))
    rgb[need] = rgb[iy[need], ix[need]]
    rgb[alpha == 0] = 0
    Image.fromarray(np.dstack([rgb, alpha]).round().astype(np.uint8), 'RGBA').save(f'{OUT}/ELB_{name}_{w}x{h}.png')
    # 同变换下的自有 alpha 版（不套现役遮罩），留作对照
    Image.fromarray(np.dstack([np.where(an_[..., None] > 0, rgb, 0), an_]).round().astype(np.uint8), 'RGBA').save(f'{B}/_work/raw/ELB_{name}_ownalpha.png')
    qa[kind] = {'sift_inliers': ninl, 'sift_matches': ng, 'F_to_piece_scale': round(sc, 4), 'rot_deg': round(rot, 3),
                'T': np.round(T, 4).tolist(), 'alpha': '=104006 现役同名件 alpha（逐像素）', 'inside_alpha_but_unpainted_pct': round(miss * 100, 3)}
json.dump(qa, open(OUT + '/ELB_2D_qa.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(qa, ensure_ascii=False, indent=1))
